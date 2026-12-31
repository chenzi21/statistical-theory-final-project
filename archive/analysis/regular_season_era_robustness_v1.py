"""Regular-season extension: first-half strength, second-half game wins."""
import gzip,csv,statistics as S,collections as C,math,json
import numpy as np
from scipy.special import expit
from scipy.stats import norm,t as student_t
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'analysis'))
from build_dataset import ROOT,audit_games,check

def inputs():
    raw=[]; standardized=[]; counts=[]; unknown=[]
    for y in range(1996,2026):
        with gzip.open(ROOT/'data'/'raw'/f'team_game_logs_{y+1}.csv.gz','rt',encoding='utf-8-sig') as f:
            rr=[{k.upper():v for k,v in row.items()} for row in csv.DictReader(f) if row['season_type']=='regular-season']
        games,teams=audit_games(y,'Regular Season',rr,{})
        games.sort(key=lambda g:(g['date'],g['gid']))
        cutoff=games[len(games)//2-1]['date']
        train=[g for g in games if g['date']<=cutoff]; test=[g for g in games if g['date']>cutoff]
        base=C.defaultdict(lambda:[0,0,0.])
        for g in train:
            for i,t in enumerate(g['pair']):
                q=base[t];q[0]+=g['pts'][i];q[1]+=g['pts'][1-i];q[2]+=g['poss']
        ag=C.defaultdict(lambda:[0.,0.,0.])
        for g in train:
            for i,t in enumerate(g['pair']):
                o=g['pair'][1-i];p=g['pts'][i];a=g['pts'][1-i];poss=g['poss']
                op,oa,oposs=base[o];op-=a;oa-=p;oposs-=poss
                assert oposs>0
                q=ag[t];q[0]+=100*p-100*oa/oposs*poss;q[1]+=100*op/oposs*poss-100*a;q[2]+=poss
        vals={t:(a/p,d/p) for t,(a,d,p) in ag.items()};assert vals.keys()==teams.keys()
        mu=[S.mean(x[k] for x in vals.values()) for k in range(2)]
        sd=[S.pstdev(x[k] for x in vals.values()) for k in range(2)]
        z={t:[(v[i]-mu[i])/sd[i] for i in range(2)] for t,v in vals.items()}
        home={}
        for r in rr:
            gid=r['GAME_ID'].zfill(10)
            if ' vs. ' in r['MATCHUP']:assert gid not in home;home[gid]=r['TEAM_ID']
            else:assert ' @ ' in r['MATCHUP']
        for g in test:
            a,b=g['pair'];h=home.get(g['gid'])
            if h is None:H=0;unknown.append((y,g['gid']))
            else:assert h in g['pair'];H=1 if h==a else -1
            for v,out in [(vals,raw),(z,standardized)]:
                o,d=[x-y for x,y in zip(v[a],v[b])]
                out.append([y,int(g['winner']==a),o,d,H])
        counts.append(dict(year=y,train=len(train),test=len(test),offense_sd=sd[0],defense_sd=sd[1]))
    return np.array(raw),np.array(standardized),counts,unknown

def fit(rows,breakpoint=2013,lag=3):
    y=rows[:,0].astype(int);w=rows[:,1];o,d,H=rows[:,2:].T;E=(y>=breakpoint).astype(float)
    X=np.column_stack((o,d,o*E,d*E,H,H*E));b=np.zeros(X.shape[1])
    def nll(v):
        q=X@v
        return np.sum(np.logaddexp(0,q)-w*q)
    for _ in range(100):
        p=expit(X@b);score=X.T@(w-p);bread=X.T@(X*(p*(1-p))[:,None])
        if np.max(np.abs(score))<1e-8:break
        step=np.linalg.solve(bread,score); alpha=1.;old=nll(b)
        while nll(b+alpha*step)>old+1e-9:
            alpha/=2;assert alpha>1e-8
        b+=alpha*step
    else:raise ArithmeticError('Newton MLE did not converge')
    years=np.unique(y);g=len(years);n=len(y);k=len(b)
    scores=np.array([X[y==yr].T@(w[y==yr]-p[y==yr]) for yr in years])
    W=np.maximum(1-np.abs(years[:,None]-years[None,:])/(lag+1),0)
    inv=np.linalg.inv(bread)
    V=inv@scores.T@W@scores@inv*g/(g-1)*(n-1)/(n-k)
    def contrast(c,alternative='greater'):
        c=np.array(c)
        e=float(c@b);se=float(np.sqrt(c@V@c));z=e/se
        return dict(effect=e,se=se,wald_z=z,p=float(norm.sf(z)) if alternative=='greater' else float(2*norm.sf(abs(z))),p_t_sensitivity=float(student_t.sf(z,g-1)) if alternative=='greater' else float(2*student_t.sf(abs(z),g-1)),ci95=[e-1.959963984540054*se,e+1.959963984540054*se],n=n,seasons=g,lag=lag)
    return dict(**contrast([0,0,1,-1,0,0]),coefficients=b.tolist(),traditional=b[:2].tolist(),modern=(b[:2]+b[2:4]).tolist(),offense_change=contrast([0,0,1,0,0,0],'two-sided'),defense_change=contrast([0,0,0,1,0,0],'two-sided'))

def tests(rows):
    def compact(z):return {k:z[k] for k in ('effect','se','p','p_t_sensitivity','ci95','n','seasons')}
    def omit(years):return rows[~np.isin(rows[:,0],list(years))]
    return dict(main=fit(rows),leave_one_out={str(y):compact(fit(omit([y]))) for y in range(1996,2026)},
        contiguous_3_year_blocks={str(y):compact(fit(omit(range(y,y+3)))) for y in range(1996,2024)},
        decade_blocks={str(k+1):compact(fit(omit({base+2*k+j for base in (1996,2006,2016) for j in (0,1)}))) for k in range(5)},
        breakpoints={str(y):compact(fit(rows,y)) for y in range(2011,2016)},lags={str(k):compact(fit(rows,lag=k)) for k in range(6)})
if __name__=='__main__':
    raw,z,counts,unknown=inputs()
    print('n',len(z),'training',sum(r['train'] for r in counts),'unknown home',unknown,flush=True)
    res={'counts':counts,'unknown_home':unknown,'standardized':tests(z),'common_raw_units':tests(raw)}
    (ROOT/'archive'/'results'/'regular_season_era_robustness_v1.json').write_text(json.dumps(res,indent=2)+'\n')
    for name in ('standardized','common_raw_units'):
        sub=res[name]
        print(name,'MAIN',sub['main'])
        for key in ['leave_one_out','contiguous_3_year_blocks','decade_blocks','breakpoints','lags']:
            vals=sub[key];v=list(vals.values())
            print(key,'positive',sum(r['effect']>0 for r in v),'sig',sum(r['p']<.05 for r in v),'n',len(v),'effect range',min(r['effect'] for r in v),max(r['effect'] for r in v),'p range',min(r['p'] for r in v),max(r['p'] for r in v))
            if key in ('decade_blocks','breakpoints','lags'):print([(k,round(r['effect'],6),round(r['p'],6)) for k,r in vals.items()])
            else:print('worst',max(vals.items(),key=lambda kv:kv[1]['p']))
