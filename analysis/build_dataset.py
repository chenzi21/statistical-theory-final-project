"""Validate archived game logs, rebuild immutable derived dataset, and compare with committed CSVs."""
import argparse
import gzip
import io
import collections as C
import csv
import datetime as dt
import hashlib
import json
import math
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
STATS = ('PTS','FGA','FTA','OREB','TOV','FGM','FG3M','FTM','FG3A')
TEAM_COLS = (
    'team_name','season','team_id','regular_season_offensive_rating',
    'regular_season_defensive_rating','playoff_offensive_rating',
    'playoff_defensive_rating','playoff_status',
    'regular_season_adjusted_offensive_advantage',
    'regular_season_adjusted_defensive_advantage',
    'playoffs_adjusted_offensive_advantage','playoffs_adjusted_defensive_advantage',
)
SERIES_COLS=('season','round','team_a','team_b','team_a_id','team_b_id','team_a_won','games')
REQUIRED = ('SEASON_ID','TEAM_ID','TEAM_NAME','GAME_ID','GAME_DATE','WL') + STATS


def check(ok, message):
    if not ok:
        raise ValueError(message)


def label(y):
    return f'{y}-{(y+1)%100:02d}'


def write_new(path, content):
    with path.open('x', encoding='utf-8') as f:
        f.write(content)


def json_new(path, obj):
    write_new(path, json.dumps(obj, ensure_ascii=False, indent=2) + '\n')


def table_new(path, rows, cols):
    with path.open('x', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader(); w.writerows(rows)


def read_csv(path):
    with path.open(newline='', encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def digest(b):
    return hashlib.sha256(b).hexdigest()


def integer(x):
    v=float(x)
    check(math.isfinite(v) and v>=0 and v.is_integer(),f'invalid boxscore count {x!r}')
    return int(v)


def date_value(x):
    for fmt in ('%Y-%m-%d','%b %d, %Y','%b %d %Y','%Y-%m-%dT%H:%M:%S'):
        try: return dt.datetime.strptime(x,fmt).date().isoformat()
        except ValueError: pass
    raise ValueError(f'unrecognized game date {x!r}')


def expected(y):
    teams=23 if y<1988 else 25 if y==1988 else 27 if y<1995 else 29 if y<2004 else 30
    gp=50 if y==1998 else 66 if y==2011 else 72 if y==2020 else 82
    return teams, 1059 if y==2019 else 1229 if y==2012 else teams*gp//2, gp


def audit_games(year, phase, rows, names):
    code='2' if phase=='Regular Season' else '4'
    by_game=C.defaultdict(list)
    # The NBA publicly confirmed Boston–Indiana (16 April 2013) was
    # canceled and never rescheduled. Some LeagueGameLog archives contain
    # two zero-stat, no-result placeholder rows for this unplayed game.
    # https://pr.nba.com/pacers-celtics-game-canceled/
    if year==2012 and phase=='Regular Season':
        canceled=[r for r in rows if str(r['GAME_ID']).zfill(10)=='0021201214']
        if canceled:
            check(len(canceled)==2 and {str(r['TEAM_ID']) for r in canceled}==
                  {'1610612738','1610612754'} and
                  all(r['WL'] in ('',None) and str(r['MIN'])=='0' and
                      all(integer(r[k])==0 for k in STATS) and
                      date_value(str(r['GAME_DATE']))=='2013-04-16'
                      for r in canceled), 'unexpected canceled Boston–Indiana rows')
            rows=[r for r in rows if str(r['GAME_ID']).zfill(10)!='0021201214']
    for row in rows:
        check(str(row['SEASON_ID'])==f'{code}{year}',f'{label(year)} {phase}: unexpected season ID, possibly special game')
        gid=str(row['GAME_ID']).zfill(10)
        check(len(gid)==10 and gid.isdigit() and gid[:3]=='00'+code and gid[3:5]==str(year%100).zfill(2),
              f'{label(year)} {phase}: unexpected Game_ID={gid}')
        tid=str(row['TEAM_ID'])
        name=str(row['TEAM_NAME']).strip()
        check(tid.isdigit() and name,'missing team identity')
        check(tid not in names or names[tid]==name,f'inconsistent team name for team {tid}')
        names[tid]=name
        v={k:integer(row[k]) for k in STATS}
        check(v['PTS']==2*v['FGM']+v['FG3M']+v['FTM'] and v['FGM']<=v['FGA'] and
              v['FTM']<=v['FTA'] and v['FG3M']<=min(v['FG3A'],v['FGM']) and v['FG3A']<=v['FGA'],
              f'boxscore arithmetic {gid}/{tid}')
        poss=v['FGA']+.44*v['FTA']-v['OREB']+v['TOV']
        check(poss>0,f'nonpositive possession estimate {gid}/{tid}')
        check(row['WL'] in ('W','L'),f'invalid WL {gid}/{tid}')
        by_game[gid].append((tid, date_value(str(row['GAME_DATE'])), row['WL'], v['PTS'], poss, row.get('PLUS_MINUS')))
    games=[]
    for gid, pair in by_game.items():
        check(len(pair)==2 and pair[0][0]!=pair[1][0],f'missing or duplicate team row: {gid}')
        a,b=sorted(pair)
        check(a[1]==b[1] and a[3]!=b[3],f'inconsistent date or tied score {gid}')
        winner=a[0] if a[3]>b[3] else b[0]
        check(a[2]==('W' if winner==a[0] else 'L') and b[2]==('W' if winner==b[0] else 'L'),
              f'WL disagrees with score {gid}')
        for team,opp in ((a,b),(b,a)):
            if team[5] not in ('',None):
                check(float(team[5])==team[3]-opp[3],f'PLUS_MINUS mismatch {gid}/{team[0]}')
        games.append(dict(gid=gid,date=a[1],pair=(a[0],b[0]),pts=(a[3],b[3]),poss=(a[4]+b[4])/2,winner=winner))
    check(games,f'empty phase: {year} {phase}')
    counts=C.Counter(t for g in games for t in g['pair'])
    if phase=='Regular Season':
        nt,ng,gp=expected(year)
        check(len(counts)==nt and len(games)==ng and
              (all(64<=v<=75 for v in counts.values()) if year==2019 else
               all(v==(81 if t in {'1610612738','1610612754'} else 82)
                   for t,v in counts.items()) if year==2012 else
               all(v==gp for v in counts.values())),
              f'schedule mismatch {label(year)}: teams={len(counts)}, games={len(games)}, '
              f'gp range={min(counts.values())}..{max(counts.values())}; expected {nt}, {ng}')
    return games,counts


def derive(year, regular_rows, playoff_rows):
    names={}
    reg,reg_count=audit_games(year,'Regular Season',regular_rows,names)
    po,po_count=audit_games(year,'Playoffs',playoff_rows,names)
    check(len(set(names.values()))==len(names),'ambiguous team name')
    check(len(po_count)==16 and po_count.keys()<=reg_count.keys(),'invalid playoff qualifiers')
    groups=C.defaultdict(list)
    for g in po: groups[g['pair']].append(g)
    check(len(groups)==15,'not exactly 15 series')
    history=C.defaultdict(list)
    series=[]
    for pair,games in groups.items():
        games.sort(key=lambda g:(g['date'],g['gid']))
        wins=C.Counter(g['winner'] for g in games)
        winner=max(pair,key=lambda t:wins[t]); loser=next(t for t in pair if t!=winner)
        check(wins[winner]>wins[loser] and games[-1]['winner']==winner and
              len(set(g['date'] for g in games))==len(games),'invalid series winner/date')
        item=dict(pair=pair,winner=winner,loser=loser,wins=wins[winner],loser_wins=wins[loser],
                  games=len(games),start=games[0]['date'],end=games[-1]['date'])
        series.append(item)
        for t in pair: history[t].append(item)
    for t,h in history.items():
        h.sort(key=lambda z:z['start'])
        check(all(h[j]['end']<h[j+1]['start'] and h[j]['winner']==t for j in range(len(h)-1)),
              f'nonchronological/nonadvancing bracket for {t}')
    rounds=C.defaultdict(list)
    for item in series:
        a,b=item['pair'];r=history[a].index(item)+1
        check(r==history[b].index(item)+1 and 1<=r<=4,'round mismatch')
        need=3 if year<2002 and r==1 else 4
        check(item['wins']==need and item['loser_wins']<need,'incomplete/overlong series')
        item['round']=r;rounds[r].append(item)
    check([len(rounds[r]) for r in range(1,5)]==[8,4,2,1],'invalid series counts')
    for r in range(1,5):
        participants=[t for s in rounds[r] for t in s['pair']]
        check(len(set(participants))==len(participants),'team appears twice in round')
        if r>1:
            check(set(participants)=={s['winner'] for s in rounds[r-1]},'invalid advancement')
    base=C.defaultdict(lambda:[0,0,0.,0])
    for g in reg:
        for i,t in enumerate(g['pair']):
            q=base[t]; q[0]+=g['pts'][i];q[1]+=g['pts'][1-i];q[2]+=g['poss'];q[3]+=int(g['winner']==t)
    status=dict.fromkeys(reg_count,'missed_playoffs')
    for r in (1,2):
        for s in rounds[r]:status[s['loser']]=['first_round','second_round'][r-1]
    rank=lambda s:(-s['loser_wins'],-base[s['loser']][3]/reg_count[s['loser']],names[s['loser']])
    for i,s in enumerate(sorted(rounds[3],key=rank),3):status[s['loser']]=str(i)
    final=rounds[4][0];status[final['winner']]='1';status[final['loser']]='2'
    def aggregate(games, regular):
        sums=C.defaultdict(lambda:[0,0,0.,0.,0.])
        for g in games:
            for i,t in enumerate(g['pair']):
                o=g['pair'][1-i];p=g['pts'][i];a=g['pts'][1-i];poss=g['poss']
                op,oa,oposs,_=base[o]
                if regular:
                    op-=a;oa-=p;oposs-=poss
                check(oposs>0,'invalid leave-one-game-out baseline')
                q=sums[t];q[0]+=p;q[1]+=a;q[2]+=poss
                q[3]+=100*p-100*oa/oposs*poss
                q[4]+=100*op/oposs*poss-100*a
        return {t: (100*p/poss,100*a/poss,ao/poss,ad/poss)
                for t,(p,a,poss,ao,ad) in sums.items()}
    rs=aggregate(reg,True); ps=aggregate(po,False)
    def fmt(v):return f'{v:.6f}' if v is not None else ''
    team_rows=[]
    for t in sorted(status,key=lambda t:names[t]):
        ro,rd,ao,ad=rs[t];pso,psd,pao,pad=ps.get(t,(None,None,None,None))
        team_rows.append(dict(zip(TEAM_COLS,[names[t],label(year),t,fmt(ro),fmt(rd),fmt(pso),fmt(psd),
                                            status[t],fmt(ao),fmt(ad),fmt(pao),fmt(pad)])))
    series_rows=[]
    for s in sorted(series,key=lambda s:(s['round'],s['pair'])):
        a,b=s['pair']
        series_rows.append(dict(zip(SERIES_COLS,[label(year),s['round'],names[a],names[b],a,b,
                                                int(s['winner']==a),s['games']])))
    audit=dict(season=label(year),regular_games=len(reg),playoff_games=len(po),
               regular_teams=len(reg_count),playoff_teams=len(po_count),series=len(series),
               series_per_round={r:len(rounds[r]) for r in range(1,5)},champion=names[final['winner']],
               validated=True)
    return team_rows,series_rows,audit



def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,help='Optional new directory for regenerated CSVs; existing files are never overwritten.')
    args=parser.parse_args()
    data=ROOT/'data'
    manifest=json.loads((data/'source_manifest_v1.json').read_text())
    teams=[];series=[]
    for a in manifest['season_audits']:
        year=int(a['season'][:4]); path=data/'raw'/f'team_game_logs_{year+1}.csv.gz'
        b=gzip.decompress(path.read_bytes())
        check(len(b)==a['provenance']['bytes'] and digest(b)==a['provenance']['sha256'],f'Source hash mismatch: {path}')
        rows=[{k.upper():v for k,v in r.items()} for r in csv.DictReader(io.StringIO(b.decode('utf-8-sig')))]
        check(all(int(r['SEASON'])==year+1 for r in rows),'wrong season')
        check(set(r['SEASON_TYPE'] for r in rows)=={'regular-season','playoffs'},'unexpected game type')
        t,s,observed=derive(year,[r for r in rows if r['SEASON_TYPE']=='regular-season'],[r for r in rows if r['SEASON_TYPE']=='playoffs'])
        for key in ('regular_games','playoff_games','regular_teams','playoff_teams','series','champion'):
            check(observed[key]==a[key],f'Audit mismatch: {year} {key}')
        teams.extend(t);series.extend(s)
    for kind,rows,cols in [('team_seasons',teams,TEAM_COLS),('playoff_series',series,SERIES_COLS)]:
        name=f'nba_{kind}_1996_2026_v1.csv'
        as_strings=[{k:str(v) for k,v in r.items()} for r in rows]
        check(as_strings==read_csv(data/name),f'Derived rows differ: {name}')
        if args.output:
            args.output.mkdir(parents=True,exist_ok=True)
            table_new(args.output/name,rows,cols)
    print(f'Validated {len(teams)} team-seasons and {len(series)} series across {len(manifest["season_audits"])} seasons.')
if __name__=='__main__':main()
