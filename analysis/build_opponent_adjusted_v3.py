"""Append opponent-adjusted efficiency advantages to immutable v2 team-season data.
Usage: python analysis/build_opponent_adjusted_v3.py /path/NBA_Data_Part_1.zip
Requires pandas/numpy. Run from the project root. Outputs are written exclusively.
"""
from pathlib import Path
import argparse,zipfile,hashlib
import pandas as pd
import numpy as np

BASE=Path('data/nba_team_seasons_n30_v2.csv')
SERIES=Path('data/nba_playoff_series_n30_v2.csv')
DEST=Path('data/nba_team_seasons_n30_v3.csv')
ROUND=Path('data/nba_team_playoff_rounds_n30_v1.csv')
VALID=Path('analysis/results/opponent_adjusted_validation_v1.csv')
GAMECOL=['season_id','season_type','game_id','game_date']+[f'{k}_{s}' for s in ('home','away') for k in ('team_id','team_name','pts','fga','fta','oreb','tov')]
PHASE={'Regular Season':'regular_season','Playoffs':'playoffs'}
def read_games(source):
    if source.suffix=='.zip':
        with zipfile.ZipFile(source) as z:
            with z.open('game.csv') as f: return pd.read_csv(f,usecols=GAMECOL,dtype={'game_id':str,'season_id':str,'team_id_home':str,'team_id_away':str})
    return pd.read_csv(source,usecols=GAMECOL,dtype={'game_id':str,'season_id':str,'team_id_home':str,'team_id_away':str})

def build(source):
    for dest in (DEST,ROUND,VALID):
        if dest.exists():raise FileExistsError(dest)
    old=pd.read_csv(BASE,dtype=str,keep_default_na=False)
    series=pd.read_csv(SERIES,dtype={'team_a_id':str,'team_b_id':str})
    g=read_games(source)
    g['year']=g.season_id.str[-4:].astype(int);g['season']=g.year.astype(str)+'-'+((g.year+1)%100).astype(str).str.zfill(2)
    g=g[g.season.isin(old.season.unique()) & g.season_type.isin(PHASE)].copy()
    assert not g.game_id.duplicated().any()
    need=[f'{k}_{s}' for s in ('home','away') for k in ('pts','fga','fta','oreb','tov')]
    assert not g[need].isna().any().any()
    g['poss']=sum(g[f'fga_{s}']+.44*g[f'fta_{s}']-g[f'oreb_{s}']+g[f'tov_{s}'] for s in ('home','away'))/2
    assert (g.poss>0).all()
    g['phase']=g.season_type.map(PHASE)
    g['pair']=g.apply(lambda r:'|'.join(sorted([r.team_id_home,r.team_id_away])),axis=1)
    series['pair']=series.apply(lambda r:'|'.join(sorted([r.team_a_id,r.team_b_id])),axis=1)
    g=g.merge(series[['season','pair','round']].rename(columns={'round':'matched_round'}),on=['season','pair'],how='left',validate='many_to_one')
    g['round']=g.matched_round.where(g.phase=='playoffs')
    assert g.loc[g.phase=='playoffs','round'].notna().all()
    # Long game table: shared possessions, team and opponent IDs, scored/allowed.
    parts=[]
    for s,t in [('home','away'),('away','home')]:
        x=g[['season','phase','game_id','game_date','poss','round']].copy()
        for target,sourcecol in [('team_id','team_id_'+s),('team_name','team_name_'+s),('opp_id','team_id_'+t),('opp_name','team_name_'+t),('points','pts_'+s),('allowed','pts_'+t)]:x[target]=g[sourcecol]
        parts.append(x)
    a=pd.concat(parts,ignore_index=True)
    regular=a[a.phase=='regular_season']
    baseline=regular.groupby(['season','team_id'],as_index=False).agg(base_points=('points','sum'),base_allowed=('allowed','sum'),base_poss=('poss','sum'),base_games=('game_id','size'))
    a=a.merge(baseline.rename(columns={'team_id':'opp_id'}),on=['season','opp_id'],validate='many_to_one')
    assert len(a)==2*len(g)
    rs=a.phase.eq('regular_season')
    # Opponent scored exactly points allowed by team i, and conceded points scored by i.
    a['ref_points']=a.base_points-a.allowed.where(rs,0)
    a['ref_allowed']=a.base_allowed-a.points.where(rs,0)
    a['ref_poss']=a.base_poss-a.poss.where(rs,0)
    assert (a.ref_poss>0).all()
    a['opponent_regular_ortg']=100*a.ref_points/a.ref_poss
    a['opponent_regular_drtg']=100*a.ref_allowed/a.ref_poss
    a['game_ortg']=100*a.points/a.poss
    a['game_drtg']=100*a.allowed/a.poss
    a['AO']=a.game_ortg-a.opponent_regular_drtg
    a['AD']=a.opponent_regular_ortg-a.game_drtg
    a['weighted_AO']=a.AO*a.poss;a['weighted_AD']=a.AD*a.poss
    def aggregate(keys):
        out=a.groupby(keys,as_index=False,dropna=True).agg(games=('game_id','size'),possessions=('poss','sum'),points=('points','sum'),allowed=('allowed','sum'),weighted_AO=('weighted_AO','sum'),weighted_AD=('weighted_AD','sum'))
        out['adjusted_offensive_advantage']=out.weighted_AO/out.possessions
        out['adjusted_defensive_advantage']=out.weighted_AD/out.possessions
        out['offensive_rating']=100*out.points/out.possessions;out['defensive_rating']=100*out.allowed/out.possessions
        return out
    team=aggregate(['season','team_id','team_name','phase'])
    assert not team.duplicated(['season','team_name','phase']).any()
    new=old.copy()
    for phase,prefix in [('regular_season','regular_season'),('playoffs','playoff')]:
        t=team[team.phase==phase].set_index(['season','team_name'])
        key=pd.MultiIndex.from_frame(new[['season','team_name']]);t=t.reindex(key)
        for metric in ('offensive_rating','defensive_rating'):
            original=pd.to_numeric(old[f'{prefix}_{metric}'],errors='coerce')
            assert np.allclose(original,t[metric].to_numpy(),atol=5.01e-7,rtol=0,equal_nan=True),f'raw rating mismatch {phase} {metric}'
        for metric in ('adjusted_offensive_advantage','adjusted_defensive_advantage'):
            new[f'{phase}_{metric}']=t[metric].to_numpy()
    assert new[old.columns].equals(old)
    assert new.filter(like='regular_season_adjusted').notna().all().all()
    assert (new.filter(like='playoffs_adjusted').notna().all(axis=1)==old.playoff_status.ne('missed_playoffs')).all()
    # Independent direct calculation for representative games across eras & phases.
    evidence=[]
    for year in ('1987-88','2000-01','2022-23'):
        for phase in ('regular_season','playoffs'):
            r=a[(a.season==year)&(a.phase==phase)].sort_values(['game_date','game_id','team_id']).iloc[0]
            opp=regular[(regular.season==year)&(regular.team_id==r.opp_id)]
            if phase=='regular_season':opp=opp[opp.game_id!=r.game_id]
            poss=sum(opp.poss);op_ortg=100*sum(opp.points)/poss;op_drtg=100*sum(opp.allowed)/poss
            AO=100*r.points/r.poss-op_drtg;AD=op_ortg-100*r.allowed/r.poss
            assert np.allclose([AO,AD],[r.AO,r.AD],atol=1e-10,rtol=0)
            tm=a[(a.season==year)&(a.phase==phase)&(a.team_id==r.team_id)]
            # Recalculate each opponent baseline from its original game rows, without group merge or stored advantages.
            totals=[0.,0.]; totalposs=0.
            for z in tm.itertuples():
                oppgames=regular[(regular.season==year)&(regular.team_id==z.opp_id)]
                if phase=='regular_season':oppgames=oppgames[oppgames.game_id!=z.game_id]
                op=sum(oppgames.poss);totals[0]+=100*z.points-100*sum(oppgames.allowed)/op*z.poss
                totals[1]+=100*sum(oppgames.points)/op*z.poss-100*z.allowed;totalposs+=z.poss
            t=team[(team.season==year)&(team.team_id==r.team_id)&(team.phase==phase)].iloc[0]
            assert np.allclose(np.array(totals)/totalposs,[t.adjusted_offensive_advantage,t.adjusted_defensive_advantage],atol=1e-10,rtol=0)
            evidence.append(dict(season=year,phase=phase,game_id=r.game_id,team=r.team_name,opponent=r.opp_name,team_points=r.points,opponent_points=r.allowed,game_possessions=r.poss,opponent_reference_games=len(opp),opponent_reference_possessions=poss,opponent_reference_points=sum(opp.points),opponent_reference_allowed=sum(opp.allowed),opponent_reference_ortg=op_ortg,opponent_reference_drtg=op_drtg,game_ortg=r.game_ortg,game_drtg=r.game_drtg,game_AO=AO,game_AD=AD,team_phase_games=len(tm),team_phase_possessions=totalposs,team_phase_AO=totals[0]/totalposs,team_phase_AD=totals[1]/totalposs))
    rounds=aggregate(['season','team_id','team_name','round'])
    rounds=rounds[['season','team_id','team_name','round','games','possessions','offensive_rating','defensive_rating','adjusted_offensive_advantage','adjusted_defensive_advantage']]
    rounds['round']=rounds['round'].astype(int)
    assert len(rounds)==900 and len(rounds[['season','team_id','round']].drop_duplicates())==900
    # Reconcile rounds to complete playoff aggregate per team-season.
    for metric in ['adjusted_offensive_advantage','adjusted_defensive_advantage']:
        rr=rounds.assign(w=rounds[metric]*rounds.possessions).groupby(['season','team_id']).agg(w=('w','sum'),p=('possessions','sum'))
        ref=team[team.phase=='playoffs'].set_index(['season','team_id'])[metric].reindex(rr.index)
        assert np.allclose(rr.w/rr.p,ref,atol=1e-10,rtol=0)
    new.to_csv(DEST,index=False,float_format='%.6f',mode='x');rounds.to_csv(ROUND,index=False,float_format='%.6f',mode='x');pd.DataFrame(evidence).to_csv(VALID,index=False,float_format='%.9f',mode='x')
    print('games',len(g),'regular',sum(g.phase=='regular_season'),'playoffs',sum(g.phase=='playoffs'),'team-season rows',len(new),'round rows',len(rounds))
    print(pd.DataFrame(evidence)[['season','phase','team','opponent','game_AO','game_AD','team_phase_AO','team_phase_AD']].to_string(index=False))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source',type=Path);build(p.parse_args().source)
