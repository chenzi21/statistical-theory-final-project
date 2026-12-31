"""Randomized split-half reliability (all teams and eventual playoff qualifiers), 1,000 splits per season."""
from methodological_components_v1 import *
from concurrent.futures import ProcessPoolExecutor
import os

CHECKPOINTS=(20,100,250,500,1000)

def rate(games,nt):
    # Same opponent-adjusted, possession-weighted metric, without unused three-point components.
    ps=[0.]*nt;gf=[0.]*nt;ga=[0.]*nt
    ao=[0.]*nt;ad=[0.]*nt
    for a,b,p,q,t in games:
        ps[a]+=t;ps[b]+=t;gf[a]+=p;gf[b]+=q;ga[a]+=q;ga[b]+=p
    for a,b,p,q,t in games:
        r=t/(ps[b]-t);s=t/(ps[a]-t)
        ao[a]+=p-(ga[b]-p)*r;ad[a]+=(gf[b]-q)*r-q
        ao[b]+=q-(ga[a]-q)*s;ad[b]+=(gf[a]-p)*s-p
    return [100*x/t for x,t in zip(ao,ps)],[100*x/t for x,t in zip(ad,ps)]

def runyear(y):
    raw=gzip.decompress((ROOT/'data'/'raw'/f'team_game_logs_{y+1}.csv.gz').read_bytes())
    rows=[{k.upper():v for k,v in r.items()} for r in csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))) if r['season_type']=='regular-season']
    games,_=audit_games(y,'Regular Season',rows,{})
    games.sort(key=lambda g:(g['date'],g['gid']))
    ids=sorted({t for g in games for t in g['pair']});nt=len(ids);index={t:i for i,t in enumerate(ids)}
    g=[(index[a],index[b],p,q,r['poss']) for r in games for a,b in [r['pair']] for p,q in [r['pts']]]
    # Verify equivalence to frozen full-season ratings.
    v=rate(g,nt)
    for r in TEAMS:
        if int(r['season'][:4])==y:
            for j,f in enumerate(('regular_season_adjusted_offensive_advantage','regular_season_adjusted_defensive_advantage')):
                assert abs(v[j][index[r['team_id']]]-float(r[f]))<0.00000051
    # Verify equivalence to original half-rating implementation for a random split.
    rng=random.Random(20261231+y);mid=len(g)//2
    check_games=games[:];rng.shuffle(check_games)
    by={(str(r['GAME_ID']).zfill(10),str(r['TEAM_ID'])):r for r in rows}
    for game in check_games:
        game['m']=tuple(int(float(by[game['gid'],t]['FG3M'])) for t in game['pair'])
        game['a']=tuple(int(float(by[game['gid'],t]['FG3A'])) for t in game['pair'])
    for half in [check_games[:mid],check_games[mid:]]:
        orig=rating(half)
        new=rate([(index[a],index[b],p,q,r['poss']) for r in half for a,b in [r['pair']] for p,q in [r['pts']]],nt)
        assert max(abs(orig[t][j]-new[j][i]) for i,t in enumerate(ids) for j in range(2))<1e-10
    rng=random.Random(20261231+y)
    playoff_ids={t for row in SERIES if int(row['season'][:4])==y for t in (row['team_a_id'],row['team_b_id'])}
    playoff_indices=[i for i,t in enumerate(ids) if t in playoff_ids]
    assert len(playoff_indices)==16
    out={};vals=[];playoff_vals=[]
    for n in range(1,1001):
        shuffled=g[:];rng.shuffle(shuffled)
        o1,d1=rate(shuffled[:mid],nt);o2,d2=rate(shuffled[mid:],nt)
        o=corr(o1,o2);d=corr(d1,d2)
        vals.append((o,d,d-o))
        po=corr([o1[i] for i in playoff_indices],[o2[i] for i in playoff_indices])
        pd=corr([d1[i] for i in playoff_indices],[d2[i] for i in playoff_indices])
        playoff_vals.append((po,pd,pd-po))
        if n in CHECKPOINTS:
            out[n]={'mean':[S.mean(row[j] for row in vals) for j in range(3)],'mcse':[S.stdev(row[j] for row in vals)/math.sqrt(n) for j in range(3)]}
            out[n]['playoff_mean']=[S.mean(row[j] for row in playoff_vals) for j in range(3)]
            out[n]['playoff_mcse']=[S.stdev(row[j] for row in playoff_vals)/math.sqrt(n) for j in range(3)]
    return y,out

if __name__=='__main__':
    seasons={}
    with ProcessPoolExecutor(max_workers=min(4,os.cpu_count() or 1)) as pool:
        for y,out in pool.map(runyear,years):
            seasons[y]=out
            print(f'{len(seasons):2}/30: {y} season done',flush=True)
    result={};playoff_result={}
    for n in CHECKPOINTS:
        v={y:out[n]['mean'] for y,out in seasons.items()}
        result[n]={name:era_summary(v,j) for j,name in enumerate(('offense','defense','defense_minus_offense'))}
        result[n]['contrast_mcse']=math.sqrt(sum((out[n]['mcse'][2]/(17 if y<2013 else 13))**2 for y,out in seasons.items()))
        vp={y:out[n]['playoff_mean'] for y,out in seasons.items()}
        playoff_result[n]={name:era_summary(vp,j) for j,name in enumerate(('offense','defense','defense_minus_offense'))}
        playoff_result[n]['contrast_mcse']=math.sqrt(sum((out[n]['playoff_mcse'][2]/(17 if y<2013 else 13))**2 for y,out in seasons.items()))
        print('playoff',n,[(name,stats['traditional'],stats['modern'],stats['change']['effect'],stats['change']['p']) for name,stats in playoff_result[n].items() if name!='contrast_mcse'],flush=True)
        print(n,[(name,stats['traditional'],stats['modern'],stats['change']['effect'],stats['change']['p']) for name,stats in result[n].items() if name!='contrast_mcse'],'MCSE',result[n]['contrast_mcse'],flush=True)
    (ROOT/'results'/'methodological_reliability_v1.json').write_text(json.dumps({'seasons':seasons,'summary':result,'playoff_only_summary':playoff_result},indent=2))
