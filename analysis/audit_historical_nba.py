"""Audit NBA game.csv; derive immutable team-season and playoff-series datasets.
Run with Python 3.10+ (standard library). Source can be a CSV or ZIP containing game.csv.
Selection is determined exclusively by coverage and validation, never statistical results.
"""
import argparse,csv,io,zipfile,collections as C,statistics as S,hashlib
from pathlib import Path
from fractions import Fraction

PHASES=('Regular Season','Playoffs')
FIELDS=['team_name','season','regular_season_offensive_rating','regular_season_defensive_rating','playoff_offensive_rating','playoff_defensive_rating','playoff_status']
REQUIRED=('pts','fga','fta','oreb','tov','fgm','fg3m','ftm','fg3a')
def write(path,rows):
    if path.exists(): raise FileExistsError(path)
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def label(y):return f'{y}-{str(y+1)[-2:]}'
def expected(y):
    teams=23 if y<1988 else 25 if y==1988 else 27 if y<1995 else 29 if y<2004 else 30
    games=50 if y==1998 else 66 if y==2011 else 72 if y==2020 else 82
    return teams,1059 if y==2019 else teams*games//2,games

def audit(source,out):
    if source.suffix=='.zip':
        with zipfile.ZipFile(source) as f: raw=f.read('game.csv')
    else: raw=source.read_bytes()
    print('game.csv sha256',hashlib.sha256(raw).hexdigest())
    groups=C.defaultdict(list)
    for r in csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))):
        if r['season_type'] in PHASES:groups[int(r['season_id'][-4:]),r['season_type']].append(r)
    audit_rows=[]; team_rows=[]; series_rows=[]
    for y in range(min(k[0] for k in groups),max(k[0] for k in groups)+1):
        problems=[]; a={'season':label(y),'start_year':y}; accum={}; playoff_groups=C.defaultdict(list); names={}
        for typ,short in zip(PHASES,['reg','po']):
            records=groups[y,typ]; ids=C.Counter(r['game_id'] for r in records); counts=C.Counter(r['team_id_'+s] for r in records for s in ('home','away'))
            stats=C.defaultdict(lambda:[0,0,Fraction(0),0,0]);accum[short]=stats
            missing=invalid=0
            for r in records:
                pair=[r['team_id_'+s] for s in ('home','away')]
                for t,s in zip(pair,('home','away')): names[t]=r['team_name_'+s]
                if any(not r[k+'_'+s].strip() for k in REQUIRED for s in ('home','away')):missing+=1;continue
                try:
                    v=[{k:Fraction(r[k+'_'+s]) for k in REQUIRED} for s in ('home','away')];p=[x['pts'] for x in v]
                    win=pair[int(p[1]>p[0])]
                    poss=[x['fga']-x['oreb']+x['tov']+Fraction(44,100)*x['fta'] for x in v]
                    assert len(set(pair))==2 and all(pair) and p[0]!=p[1] and min(poss)>0
                    assert all(r['wl_'+s]==('W' if t==win else 'L') for t,s in zip(pair,('home','away')))
                    for x in v:
                        assert all(z>=0 and z.denominator==1 for z in x.values())
                        assert x['pts']==2*x['fgm']+x['fg3m']+x['ftm']
                        assert x['fgm']<=x['fga'] and x['ftm']<=x['fta'] and x['fg3m']<=min(x['fg3a'],x['fgm']) and x['fg3a']<=x['fga']
                except (ValueError,ZeroDivisionError,AssertionError):invalid+=1;continue
                for i,t in enumerate(pair):
                    z=stats[t];z[0]+=p[i];z[1]+=p[1-i];z[2]+=sum(poss)/2;z[3]+=int(t==win);z[4]+=1
                if short=='po':playoff_groups[tuple(sorted(pair))].append((r['game_date'],r['game_id'],win))
            a.update({short+'_games':len(records),short+'_teams':len(counts),short+'_min_gp':min(counts.values(),default=0),short+'_max_gp':max(counts.values(),default=0),short+'_missing_required_games':missing,short+'_invalid_games':invalid,short+'_duplicate_ids':sum(v-1 for v in ids.values())})
            if not records:problems.append(short+' absent')
            if missing:problems.append(short+' missing stats')
            if invalid:problems.append(short+' invalid stats')
            if any(v>1 for v in ids.values()):problems.append(short+' duplicate IDs')
            if y>=1983 and short=='reg':
                nt,ng,gp=expected(y)
                if len(counts)!=nt or len(records)!=ng or (y!=2019 and any(v!=gp for v in counts.values())) or (y==2019 and any(not 64<=v<=75 for v in counts.values())):problems.append('regular schedule mismatch')
        if y<1983:problems.append('pre-16-team playoff era (not comparable)')
        # Reconstruct rounds from each team's chronological series history, not old game ID prefixes.
        status=dict.fromkeys(accum['reg'],'missed_playoffs'); series=[]; champion=''; bracket_ok=False
        if not problems:
            history=C.defaultdict(list)
            try:
                assert len(playoff_groups)==15 and len(accum['po'])==16 and set(accum['po'])<=set(accum['reg'])
                for pair,g in playoff_groups.items():
                    g.sort(); w=C.Counter(x[2] for x in g); winner=max(pair,key=lambda t:w[t]); loser=next(t for t in pair if t!=winner)
                    assert w[winner]>w[loser] and g[-1][2]==winner and len({x[0] for x in g})==len(g)
                    item={'pair':pair,'start':g[0][0],'end':g[-1][0],'winner':winner,'loser':loser,'games':len(g),'wins':w[winner],'loser_wins':w[loser]}
                    series.append(item)
                    for t in pair:history[t].append(item)
                for t,h in history.items():h.sort(key=lambda x:x['start']);assert all(h[i]['end']<h[i+1]['start'] and h[i]['winner']==t for i in range(len(h)-1))
                rounds=C.defaultdict(list)
                for item in series:
                    p,q=item['pair'];r=history[p].index(item)+1;assert r==history[q].index(item)+1
                    need=3 if y<2002 and r==1 else 4
                    assert item['wins']==need and item['loser_wins']<need
                    item['round']=r;rounds[r].append(item)
                assert [len(rounds[r]) for r in range(1,5)]==[8,4,2,1]
                for r in range(1,5):
                    participants=[t for s in rounds[r] for t in s['pair']];assert len(set(participants))==len(participants)
                    if r>1:assert set(participants)=={s['winner'] for s in rounds[r-1]}
                for r in (1,2):
                    for s in rounds[r]:status[s['loser']]=['first_round','second_round'][r-1]
                # Original CSV orders conference losers by series wins then regular win percentage.
                def rank(s):
                    d=accum['reg'][s['loser']];return (-s['loser_wins'],-Fraction(d[3],d[4]),names[s['loser']])
                for i,s in enumerate(sorted(rounds[3],key=rank),3):status[s['loser']]=str(i)
                final=rounds[4][0];status[final['winner']]='1';status[final['loser']]='2';champion=names[final['winner']];bracket_ok=True
            except AssertionError:problems.append('invalid/incomplete playoff bracket')
        a.update(bracket_valid=bracket_ok,champion=champion,eligible=not problems,reason='; '.join(problems));audit_rows.append(a)
        if problems:continue
        def ratings(z):return (f'{float(100*z[0]/z[2]):.6f}',f'{float(100*z[1]/z[2]):.6f}') if z else ('','')
        for t in sorted(status,key=lambda t:names[t]):
            ro,rd=ratings(accum['reg'][t]);po,pd=ratings(accum['po'].get(t));team_rows.append(dict(zip(FIELDS,[names[t],label(y),ro,rd,po,pd,status[t]])))
        for s in sorted(series,key=lambda x:(x['round'],x['pair'])):
            p,q=s['pair'];series_rows.append(dict(season=label(y),round=s['round'],team_a=names[p],team_b=names[q],team_a_id=p,team_b_id=q,team_a_won=int(s['winner']==p),games=s['games']))
    out.mkdir(parents=True,exist_ok=True)
    write(out/'historical_season_audit_v1.csv',audit_rows)
    for n in (10,20,25,30):
        years=[a['season'] for a in audit_rows if a['eligible']][-n:]
        if len(years)<n:continue
        write(out/f'nba_team_seasons_n{n}_v2.csv',[r for r in team_rows if r['season'] in years]);write(out/f'nba_playoff_series_n{n}_v2.csv',[r for r in series_rows if r['season'] in years]);print(n,years[0],years[-1],len([r for r in team_rows if r['season'] in years]))
    print('eligible:',[a['season'] for a in audit_rows if a['eligible']]);print('rejected since 1983:',[(a['season'],a['reason']) for a in audit_rows if a['start_year']>=1983 and not a['eligible']])
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('output',type=Path);args=p.parse_args();audit(args.source,args.output)
