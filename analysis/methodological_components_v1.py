"""Supplementary measurement checks: 20-split diagnostics and defensive scoring decomposition."""
import sys, csv, gzip, io, collections as C, statistics as S, math, random, json, time
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
from build_dataset import read_csv,audit_games
from model import estimate, hessian_scores, solve,dot
from era_shift_robustness_v1 import Z,fit,TEAMS,SERIES
R=random.Random(20261231)
years=list(range(1996,2026))
def corr(a,b): return S.correlation(a,b)
def rating(games):
    # p3 is a season- or half-specific common league conversion rate.
    p3=sum(sum(g['m']) for g in games)/sum(sum(g['a']) for g in games)
    base=C.defaultdict(lambda:[0.,0.,0.,0.,0.,0.])
    for g in games:
        for i,t in enumerate(g['pair']):
            j=1-i
            vol=3*p3*g['a'][i]; conv=3*g['m'][i]-vol
            oth=g['pts'][i]-3*g['m'][i]
            for k,v in enumerate((g['pts'][i],g['pts'][j],g['poss'],vol,conv,oth)):base[t][k]+=v
    adv=C.defaultdict(lambda:[0.]*6)
    for g in games:
        poss=g['poss']
        for i,t in enumerate(g['pair']):
            j=1-i;o=g['pair'][j];opp=base[o];den=opp[2]-poss
            q=adv[t];q[0]+=poss
            q[1]+=100*(g['pts'][i]-(opp[1]-g['pts'][i])/den*poss)
            q[2]+=100*((opp[0]-g['pts'][j])/den*poss-g['pts'][j])
            vol=3*p3*g['a'][j]; conv=3*g['m'][j]-vol;oth=g['pts'][j]-3*g['m'][j]
            for k,v in enumerate((vol,conv,oth),3):q[k]+=100*((opp[k]-v)/den*poss-v)
    out={t:[v/q[0] for v in q[1:]] for t,q in adv.items()}
    for vals in out.values():assert abs(vals[1]-sum(vals[2:]))<1e-10
    return out
def era_summary(rows,k):
    a=[v[k] for y,v in rows.items() if y<2013];b=[v[k] for y,v in rows.items() if y>=2013]
    _,contrast=estimate([(y,v[k],[1,int(y>=2013)]) for y,v in rows.items()],linear=True)
    return dict(traditional=S.mean(a),modern=S.mean(b),change=contrast([0,1],'two-sided'))
def fit_features(metrics, fields, standardized):
    X=[]; names=list(fields);n=len(names)
    for y in years:
        season=metrics[y];ids=list(season)
        cols=[[season[t][f] if isinstance(f,int) else sum(season[t][i] for i in f) for t in ids] for f in fields]
        mu=[S.mean(c) for c in cols];sd=[S.pstdev(c) for c in cols]
        z={t:[(col[i]-m)/s if standardized else col[i] for col,m,s in zip(cols,mu,sd)] for i,t in enumerate(ids)}
        for s in SERIES:
            if int(s['season'][:4])!=y:continue
            d=[a-b for a,b in zip(z[str(s['team_a_id'])],z[str(s['team_b_id'])])]
            X.append((y,int(s['team_a_won']),d+[x*int(int(s['round'])>=3) for x in d]+[x*int(y>=2013) for x in d]))
    b,c=estimate(X)
    eye=lambda i:[int(j==i) for j in range(3*n)]
    out=dict(coefficients=b,changes=[c(eye(2*n+i),'two-sided') for i in range(n)],traditional=[b[i]+.2*b[i+n] for i in range(n)],modern=[b[i]+.2*b[i+n]+b[i+2*n] for i in range(n)])
    out['offense_minus_component_changes']=[c([a-b for a,b in zip(eye(2*n),eye(2*n+i))],'greater') for i in range(1,n)]
    return out
def main():
    metrics={}; chrono={};chrono_po={};random_split={};random_po={};spreads={};correlations={};component_corr={};three_share={};counts={}
    for y in years:
        raw=gzip.decompress((ROOT/'data'/'raw'/f'team_game_logs_{y+1}.csv.gz').read_bytes())
        rows=[{k.upper():v for k,v in r.items()} for r in csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))) if r['season_type']=='regular-season']
        games,_=audit_games(y,'Regular Season',rows,{})
        by={(str(r['GAME_ID']).zfill(10),str(r['TEAM_ID'])):r for r in rows}
        for g in games:
            g['m']=tuple(int(float(by[g['gid'],t]['FG3M'])) for t in g['pair'])
            g['a']=tuple(int(float(by[g['gid'],t]['FG3A'])) for t in g['pair'])
        games.sort(key=lambda g:(g['date'],g['gid']))
        vals=rating(games);metrics[y]=vals
        ids=sorted(vals);poids=[t for t in ids if any(int(s['season'][:4])==y and t in (s['team_a_id'],s['team_b_id']) for s in SERIES)]
        assert len(poids)==16
        for r in TEAMS:
            if int(r['season'][:4])==y:
                for k,f in enumerate(('regular_season_adjusted_offensive_advantage','regular_season_adjusted_defensive_advantage')):
                    assert abs(vals[r['team_id']][k]-float(r[f]))<0.00000051
        def hcorr(g1,g2,ids):
            v1=rating(g1);v2=rating(g2)
            r=[corr([v1[t][j] for t in ids],[v2[t][j] for t in ids]) for j in range(5)]
            r.append(corr([v1[t][2]+v1[t][4] for t in ids],[v2[t][2]+v2[t][4] for t in ids]))
            return r
        # Split the chronological league schedule near the midpoint; never split games.
        mid=len(games)//2;g1,g2=games[:mid],games[mid:]
        chrono[y]=hcorr(g1,g2,ids);chrono_po[y]=hcorr(g1,g2,poids)
        counts[y]=[min(C.Counter(t for g in h for t in g['pair']).values()) for h in (g1,g2)]
        rr=[];rrpo=[]
        for _ in range(20):
            shuffled=games[:];R.shuffle(shuffled)
            a=rating(shuffled[:mid]);b=rating(shuffled[mid:])
            for subset,dest in [(ids,rr),(poids,rrpo)]:
                row=[corr([a[t][j] for t in subset],[b[t][j] for t in subset]) for j in range(5)]
                row.append(corr([a[t][2]+a[t][4] for t in subset],[b[t][2]+b[t][4] for t in subset]))
                dest.append(row)
        random_split[y]=[S.mean(row[j] for row in rr) for j in range(6)]
        random_po[y]=[S.mean(row[j] for row in rrpo) for j in range(6)]
        spreads[y]=[S.pstdev([vals[t][j] for t in ids]) for j in range(5)]
        correlations[y]=[corr([vals[t][0] for t in ss],[vals[t][1] for t in ss]) for ss in (ids,poids)]
        component_corr[y]=[corr([vals[t][i] for t in ids],[vals[t][j] for t in ids]) for i,j in [(2,3),(2,4),(3,4)]]
        three_share[y]=[sum(sum(g['a']) for g in games)/sum(2*g['poss'] for g in games)*100]
    print('GAMES VALIDATED. Split halves complete.',flush=True)
    out={}
    for name,rs in [('chronological_all',chrono),('chronological_playoff_teams',chrono_po),('random_all',random_split),('random_playoff_teams',random_po)]:
        rs={y: r+[r[1]-r[0]] for y,r in rs.items()}
        out[name]={'years':rs,'summaries':{k:era_summary(rs,i) for i,k in enumerate(['offense','defense','volume','conversion','other','nonconversion','defense_minus_offense'])}}
        print(name,[(k,round(v['traditional'],4),round(v['modern'],4),round(v['change']['p'],4)) for k,v in out[name]['summaries'].items()],flush=True)
    for name,rs,labels in [('raw_sd',spreads,['offense','defense','volume','conversion','other']),('offense_defense_correlation',correlations,['all','playoff']),('component_correlation',component_corr,['volume_conversion','volume_other','conversion_other']),('three_attempts_per_100',three_share,['attempts'])]:
        out[name]={k:era_summary(rs,i) for i,k in enumerate(labels)}
    out['half_min_games']=counts
    for fields,name in [([0,1],'original'),([0,(2,4),3],'two_defensive_components'),([0,2,3,4],'three_defensive_components'),([0,(2,4)],'exclude_conversion'),([0,2],'volume_only')]:
        for std in [False,True]:
            key=name+('_std' if std else '_raw')
            out[key]=fit_features(metrics,fields,std)
            print(key,[(round(a,4),round(b,4),round(c['effect'],4),round(c['p'],5)) for a,b,c in zip(out[key]['traditional'],out[key]['modern'],out[key]['changes'])],flush=True)
    (ROOT/'results'/'methodological_components_v1.json').write_text(json.dumps(out,indent=2))
if __name__=='__main__':main()
