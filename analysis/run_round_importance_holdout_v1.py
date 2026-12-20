"""Execute frozen protocol at commit 70df89a; no fitting for primary predictions.
Run from project root. Inputs: data/test_raw_v1/team_game_logs_{2023..2026}.csv.
Requires numpy, pandas, scipy. Outputs are new versioned files only.
"""
from pathlib import Path
import hashlib,json
import numpy as np,pandas as pd
from scipy.special import expit
from scipy.stats import rankdata
from scipy.optimize import linprog
from compare_sample_windows import logistic

RAW=Path('data/test_raw_v1')
TRAIN=Path('data/nba_team_seasons_n30_v3.csv')
TRAIN_SERIES=Path('data/nba_playoff_series_n30_v2.csv')
HASHES={TRAIN:'0e9a9bfa26cd947d761d360c8aceb514505e1276a003200cb54abd5ab8ae060a',
        TRAIN_SERIES:'46cecbad99f9ffcdab2e076bfd8bcbd6fc67b7175355e0ccad1d322bc0ab9a2d'}
OUT=Path('analysis/results')
TEAM_OUT=Path('data/nba_team_seasons_test_2024_2026_v1.csv')
SERIES_OUT=Path('data/nba_playoff_series_test_2024_2026_v1.csv')
PRED_OUT=OUT/'round_importance_test_predictions_v1.csv'
METRIC_OUT=OUT/'round_importance_test_metrics_v1.csv'
AUDIT_OUT=OUT/'round_importance_test_audit_v1.json'
# Frozen prediction coefficients, protocol section 4.
B1=np.array([-0.05065483872688821,0.4556306180752644,0.1400746678833045,0.6111287228481632,1.327083910441583,0.9964119180557858,-0.7562334816035409,-0.1988533337002954])
B0=np.array([-0.03790023079747184,0.4437608747861349,0.041157917288037485,0.522569686433384,1.236814964120681,1.0435518305539346,-0.4178214506215083])
# NBA.com official bracket: winner, loser, loser wins, in round order.
# https://www.nba.com/news/2024-nba-playoffs-schedule
# https://www.nba.com/news/2025-nba-playoffs-schedule
# https://www.nba.com/news/2026-nba-playoffs-schedule
OFFICIAL={
2024:['BOS MIA 1','NYK PHI 2','IND MIL 2','CLE ORL 3','OKC NOP 0','DEN LAL 1','MIN PHX 0','DAL LAC 2','BOS CLE 1','IND NYK 3','DAL OKC 2','MIN DEN 3','BOS IND 0','DAL MIN 1','BOS DAL 1'],
2025:['CLE MIA 0','BOS ORL 1','NYK DET 2','IND MIL 1','OKC MEM 0','GSW HOU 3','MIN LAL 1','DEN LAC 3','IND CLE 1','NYK BOS 2','OKC DEN 3','MIN GSW 1','IND NYK 2','OKC MIN 1','OKC IND 3'],
2026:['DET ORL 3','PHI BOS 3','NYK ATL 2','CLE TOR 3','OKC PHX 0','SAS POR 1','MIN DEN 2','LAL HOU 2','CLE DET 3','NYK PHI 0','OKC LAL 0','SAS MIN 2','NYK CLE 0','SAS OKC 3','NYK SAS 1']}
ROUNDS=[1]*8+[2]*4+[3]*2+[4]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def season_label(y):return f'{y-1}-{y%100:02d}'

def build(year):
 p=RAW/f'team_game_logs_{year}.csv'
 a=pd.read_csv(p,dtype={'game_id':str,'season_id':str})
 label=season_label(year); orig=len(a)
 assert a.season.eq(year).all()
 a=a[a.season_type.isin(['regular-season','playoffs'])].copy()
 assert a.season_id.isin([f'2{year-1}',f'4{year-1}']).all()
 assert a.game_id.str.fullmatch(r'00[24]\d{7}').all()
 assert (a.game_id.str[2]==a.season_id.str[0]).all()
 assert not a.duplicated(['game_id','team_id']).any()
 required=['team_id','team_name','team_abbreviation','game_date','matchup','wl','pts','fga','fta','oreb','tov']
 assert a[required].notna().all().all()
 assert (a[['pts','fga','fta','oreb','tov']]>=0).all().all()
 assert a.groupby('game_id').size().eq(2).all()
 assert a.groupby('game_id').game_date.nunique().eq(1).all()
 assert a.groupby('game_id').wl.nunique().eq(2).all() and set(a.wl)=={'W','L'}
 # Neutral-site games (NBA Cup semifinal and international games) may use @ on both sides.
 # Home/away is not a model feature; validate reciprocal team abbreviations instead.
 assert a.matchup.str.fullmatch(r'[A-Z]{3} (?:vs\.|@) [A-Z]{3}').all()
 neutral=a.groupby('game_id').matchup.apply(lambda x:x.str.contains(' @ ',regex=False).sum()==2)
 assert a.groupby('game_id').matchup.apply(lambda x:x.str.contains(' vs. ',regex=False).sum()<=1).all()
 assert a.groupby('team_id').team_name.nunique().eq(1).all()
 assert a.groupby('team_name').team_id.nunique().eq(1).all()
 a['season']=label
 a['individual_poss']=a.fga+.44*a.fta-a.oreb+a.tov
 a['poss']=a.groupby('game_id').individual_poss.transform('mean')
 assert np.isfinite(a.poss).all() and (a.poss>0).all()
 a=a.merge(a[['game_id','team_id','team_name','team_abbreviation','pts']].rename(columns={'team_id':'opp_id','team_name':'opp_name','team_abbreviation':'opp_abbr','pts':'allowed'}),on='game_id')
 a=a[a.team_id!=a.opp_id].copy()
 assert len(a)==orig
 assert (a.matchup.str[:3]==a.team_abbreviation).all() and (a.matchup.str[-3:]==a.opp_abbr).all()
 assert ((a.pts>a.allowed)==a.wl.eq('W')).all()
 assert (a.pts-a.allowed==a.plus_minus).all()
 # Shooting identity; all exact integer boxscore components.
 assert (a.pts==2*a.fgm+a.fg3m+a.ftm).all()
 rs=a[a.season_type=='regular-season'].copy()
 po=a[a.season_type=='playoffs'].copy()
 assert len(rs)==2460 and rs.team_id.nunique()==30 and rs.groupby('team_id').size().eq(82).all()
 base=rs.groupby('team_id')[['pts','allowed','poss']].sum().add_prefix('base_')
 a=a.join(base,on='opp_id');isrs=a.season_type.eq('regular-season')
 a['ref_poss']=a.base_poss-a.poss.where(isrs,0)
 assert (a.ref_poss>0).all()
 a['weighted_AO']=a.poss*(100*a.pts/a.poss-100*(a.base_allowed-a.pts.where(isrs,0))/a.ref_poss)
 a['weighted_AD']=a.poss*(100*(a.base_pts-a.allowed.where(isrs,0))/a.ref_poss-100*a.allowed/a.poss)
 q=a.groupby(['team_name','team_id','season_type'])[['pts','allowed','poss','weighted_AO','weighted_AD']].sum()
 q['offensive_rating']=100*q.pts/q.poss;q['defensive_rating']=100*q.allowed/q.poss
 q['adjusted_offensive_advantage']=q.weighted_AO/q.poss;q['adjusted_defensive_advantage']=q.weighted_AD/q.poss
 fields=['offensive_rating','defensive_rating','adjusted_offensive_advantage','adjusted_defensive_advantage']
 reg=q.xs('regular-season',level='season_type')[fields].add_prefix('regular_season_')
 pl=q.xs('playoffs',level='season_type')[fields].rename(columns={x:('playoffs_' if 'adjusted' in x else 'playoff_')+x for x in fields})
 team=reg.join(pl).reset_index();team['season']=label
 po['series_id']=po.game_id.str[:-1];po['round']=po.game_id.str[7].astype(int)
 assert po.team_id.nunique()==16
 series=[];official=set();survivors=set(po.loc[po['round']==1,'team_id']);assert len(survivors)==16
 name=team.set_index('team_id').team_name.to_dict()
 for r,inround in po.groupby('round'):
  assert set(inround.team_id)==survivors
  assert inround.groupby('team_id').series_id.nunique().eq(1).all()
  next_survivors=set()
  for sid,g in inround.groupby('series_id'):
   ids=sorted(g.team_id.unique());assert len(ids)==2
   assert 4<=g.game_id.nunique()<=7
   assert set(g.game_id.str[-1].astype(int))==set(range(1,g.game_id.nunique()+1))
   wins=g[g.wl=='W'].team_id.value_counts();assert wins.max()==4 and (wins==4).sum()==1
   winner=int(wins.idxmax());loser=next(i for i in ids if i!=winner)
   assert g[g.game_id==g.game_id.max()].loc[lambda x:x.wl=='W','team_id'].iloc[0]==winner
   next_survivors.add(winner)
   abbr=g.set_index('team_id').team_abbreviation.to_dict()
   official.add((r,abbr[winner],abbr[loser],g.game_id.nunique()-4))
   series.append(dict(season=label,round=r,team_a=name[ids[0]],team_b=name[ids[1]],team_a_id=ids[0],team_b_id=ids[1],team_a_won=int(winner==ids[0]),games=g.game_id.nunique(),series_id=sid))
  survivors=next_survivors
 assert len(survivors)==1
 s=pd.DataFrame(series)
 assert s.groupby('round').size().to_dict()=={1:8,2:4,3:2,4:1}
 if year in OFFICIAL:
  expected={(r,w,l,int(n)) for r,(w,l,n) in zip(ROUNDS,[x.split() for x in OFFICIAL[year]])}
  assert official==expected,(official-expected,expected-official)
 status={i:'missed_playoffs' for i in team.team_id}
 for z in s.itertuples():
  loser=z.team_b_id if z.team_a_won else z.team_a_id;winner=z.team_a_id if z.team_a_won else z.team_b_id
  status[loser]={1:'first_round',2:'second_round',3:'3',4:'2'}[z.round]
  if z.round==4:status[winner]='1'
 team['playoff_status']=team.team_id.map(status)
 team=team[['team_name','season','team_id','regular_season_offensive_rating','regular_season_defensive_rating','playoff_offensive_rating','playoff_defensive_rating','playoff_status','regular_season_adjusted_offensive_advantage','regular_season_adjusted_defensive_advantage','playoffs_adjusted_offensive_advantage','playoffs_adjusted_defensive_advantage']]
 num=[c for c in team if 'rating' in c or 'advantage' in c]
 team[num]=team[num].round(6)
 audit={'season':label,'source':f'https://github.com/sportsdataverse/sportsdataverse-data/releases/download/nba_stats_team_game_logs/team_game_logs_{year}.csv','sha256':sha(p),'regular_games':len(rs)//2,'playoff_games':len(po)//2,'team_seasons':len(team),'series':len(s),'playoff_qualifiers':po.team_id.nunique(),'official_bracket_match':year in OFFICIAL,'neutral_site_both_away_markers':int(neutral.sum()),'all_checks_passed':True}
 return team,s,audit

def auc(y,p):
 n1=y.sum();n0=len(y)-n1
 return float((rankdata(p)[y==1].sum()-n1*(n1+1)/2)/(n0*n1)) if n0*n1 else np.nan

def summarize(g,label):
 y=g.team_a_won.to_numpy();row={'scope':label,'n':len(g),'improvement':g.improvement.mean()}
 for m in ['M0','M1']:
  p=g[f'p_{m}'].to_numpy()
  row.update({f'{m}_log_loss':g[f'loss_{m}'].mean(),f'{m}_brier':np.mean((p-y)**2),f'{m}_accuracy':np.mean((p>=.5)==y),f'{m}_auc':auc(y,p)})
 return row

def main():
 for p in (TEAM_OUT,SERIES_OUT,PRED_OUT,METRIC_OUT,AUDIT_OUT):assert not p.exists(),p
 for p,h in HASHES.items():assert sha(p)==h
 o,os,oa=build(2023)
 train=pd.read_csv(TRAIN,dtype={'playoff_status':str})
 cols=[c for c in train if 'rating' in c or 'advantage' in c]
 t=train[train.season=='2022-23'].merge(o,on=['team_name','season'],validate='one_to_one',suffixes=('_old','_new'))
 assert len(t)==30
 for c in cols:assert np.allclose(t[c+'_old'],t[c+'_new'],rtol=0,atol=1e-9,equal_nan=True),c
 orig_series=pd.read_csv(TRAIN_SERIES);keys=['season','round','team_a_id','team_b_id','team_a_won','games']
 assert set(map(tuple,os[keys].to_numpy()))==set(map(tuple,orig_series[orig_series.season=='2022-23'][keys].to_numpy()))
 oa['discovery_overlap_all_rating_columns_match_to_6_decimals']=True
 oa['discovery_overlap_series_exact_match']=True
 tlist=[];slist=[];audits=[oa]
 for year in [2024,2025,2026]:
  t,s,a=build(year); tlist.append(t);slist.append(s);audits.append(a)
 t=pd.concat(tlist,ignore_index=True);s=pd.concat(slist,ignore_index=True)
 assert len(t)==90 and len(s)==45 and set(t.season)==set(s.season)
 assert s.groupby('round').size().to_dict()=={1:24,2:12,3:6,4:3}
 for k,col in [('O','regular_season_adjusted_offensive_advantage'),('D','regular_season_adjusted_defensive_advantage')]:
  t[k]=t.groupby('season')[col].transform(lambda x:(x-x.mean())/x.std(ddof=0))
 p=s.copy()
 for side in ['a','b']:
  lookup=t[['season','team_id','O','D']].rename(columns={'team_id':'team_'+side+'_id','O':'O_'+side,'D':'D_'+side})
  p=p.merge(lookup,on=['season','team_'+side+'_id'],validate='many_to_one')
 assert len(p)==45 and p[['O_a','O_b','D_a','D_b']].notna().all().all()
 o=(p.O_a-p.O_b).to_numpy();d=(p.D_a-p.D_b).to_numpy();r=p['round'].to_numpy();late=r>=3;y=p.team_a_won.to_numpy()
 p['deltaO']=o;p['deltaD']=d;p['phase']=np.where(late,'late','early')
 base=np.c_[np.ones(len(p)),r==2,r==3,r==4,o,d]
 X1=np.c_[base,o*late,d*late];X0=np.c_[base,(o+d)*late]
 for m,X,b in [('M0',X0,B0),('M1',X1,B1)]:
  eta=X@b;p[f'p_{m}']=expit(eta);p[f'loss_{m}']=np.logaddexp(0,eta)-y*eta
 p['improvement']=p.loss_M0-p.loss_M1
 metrics=[summarize(p,'pooled')]
 for k,g in p.groupby('season'):metrics.append(summarize(g,k))
 for k,g in p.groupby('phase'):metrics.append(summarize(g,k))
 for (k,ph),g in p.groupby(['season','phase']):metrics.append(summarize(g,k+' '+ph))
 metrics=pd.DataFrame(metrics)
 success=bool(metrics.iloc[0].improvement>0 and (metrics.iloc[1:4].improvement>0).sum()>=2)
 # Optional descriptive fit, not primary. Full rank and exact LP separation check.
 mat=X1*(2*y-1)[:,None]
 lp=linprog(np.zeros(X1.shape[1]),A_ub=-np.r_[mat,mat.sum(axis=0)[None,:]],b_ub=np.r_[np.zeros(len(y)),-1],bounds=[(None,None)]*X1.shape[1],method='highs')
 optional={'rank':int(np.linalg.matrix_rank(X1)),'separation_lp_status':int(lp.status)}
 if optional['rank']==8 and lp.status==2:
  try:
   b,_=logistic(X1,y,p.season);optional.update(theta=float(b[-1]-b[-2]),beta_O=float(b[4]),beta_D=float(b[5]),gamma_O=float(b[6]),gamma_D=float(b[7]))
  except RuntimeError as ex:optional['error']=str(ex)
 audit={'frozen_protocol_commit':'70df89abe44bafcbb9bc934bb8d365eb0af20a30','inputs':audits,'criteria_met':success,'positive_seasons':int((metrics.iloc[1:4].improvement>0).sum()),'descriptive_test_fit':optional,'inference':'No confirmatory cluster Wald test/CI: three seasons.'}
 t.drop(columns=['O','D']).to_csv(TEAM_OUT,index=False,float_format='%.6f',mode='x')
 s.to_csv(SERIES_OUT,index=False,mode='x');p.to_csv(PRED_OUT,index=False,mode='x');metrics.to_csv(METRIC_OUT,index=False,mode='x')
 with AUDIT_OUT.open('x') as f:json.dump(audit,f,indent=2)
 print(metrics.to_string(index=False));print(json.dumps(audit,indent=2))
if __name__=='__main__':main()
