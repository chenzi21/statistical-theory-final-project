"""Exploratory wild score bootstrap sensitivity: fixed era model, 50,000 draws per method."""
import sys,random,math,json,statistics as S,collections as C,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
from era_shift_robustness_v1 import Z
from model import estimate,hessian_scores,solve,dot,sigmoid
X=[(y,w,[o,d,o*int(r>=3),d*int(r>=3),o*int(y>=2013),d*int(y>=2013)]) for y,w,o,d,r in Z]
c=[0.,0.,0.,0.,1.,-1.];years=sorted({y for y,*_ in X});G=len(years);n=len(X);k=len(c);fac=G/(G-1)*(n-1)/(n-k)
B=50000
def var(u,lag):
    return fac*(sum(v*v for v in u)+sum(2*(1-j/(lag+1))*sum(a*b for a,b in zip(u[:-j],u[j:])) for j in range(1,lag+1)))
def cluster_parts(b,center):
    H,Ss=hessian_scores(X,b);s=[Ss[y] for y in years]
    a=solve(H,c)
    obs=[dot(a,v) for v in s]
    if center:
        mu=[S.mean(v[i] for v in s) for i in range(k)]
        s=[[v-m for v,m in zip(g,mu)] for g in s]
    # Influence scores and first order re-estimation adjustment:
    # pseudo beta increment is sum_g H^-1 S_g w_g;
    # pseudo residual score is S_g w_g - H_g increment.
    if center:
        # Restrict nuisance estimation to beta_O,beta_D,gamma_O,gamma_D,theta_common.
        P=[[float(i==j) if j<4 else float(i>=4) for j in range(5)] for i in range(6)]
        RH=[[sum(P[i][j]*H[i][l]*P[l][m] for i in range(6) for l in range(6)) for m in range(5)] for j in range(5)]
        invs=[]
        for v in s:
            rv=[sum(P[i][j]*v[i] for i in range(6)) for j in range(5)]
            d=solve(RH,rv)
            invs.append([dot(row,d) for row in P])
    else:
        invs=[solve(H,v) for v in s]
    hproj=[]
    for y in years:
        q=[0.]*k
        for yy,w,x in X:
            if y!=yy:continue
            p=sigmoid(dot(x,b));v=p*(1-p)*dot(x,a)
            for i in range(k):q[i]+=x[i]*v
        hproj.append(q)
    return obs,[dot(a,v) for v in s],invs,hproj
def run(parts,lag,obs_z,seed,style):
    obs,u,invs,hproj=parts;rng=random.Random(seed)
    exceed=0; vs=[]; deltas=[]; invalid=0
    # Independent Rademacher sign for lag=0; adjacent seasons share
    # innovations in the moving-average multiplier for lag>0.
    # Correlation at gap j is 1-j/(lag+1), matching Bartlett HAC.
    for _ in range(B):
        if style=='gaussian':
            e=[rng.gauss(0,1) for _ in range(G+lag)]
        else:
            e=[2*rng.getrandbits(1)-1 for _ in range(G+lag)]
        if lag: w=[sum(e[i:i+lag+1])/math.sqrt(lag+1) for i in range(G)]
        else:w=e
        du=[aa*bb for aa,bb in zip(u,w)];v=sum(du)
        step=[sum(s[j]*m for s,m in zip(invs,w)) for j in range(k)]
        residual=[z-dot(q,step) for q,z in zip(hproj,du)]
        vv=var(residual,lag)
        if vv<=1e-18:
            invalid+=1;continue
        zz=v/math.sqrt(vv)
        exceed+=int(zz>=obs_z);vs.append(zz);deltas.append(v)
    p=(exceed+1)/(len(vs)+1)
    vs.sort();deltas.sort()
    edges=[i/4 for i in range(-24,25)]
    counts=[sum(1 for z in vs if left <= z < right) for left,right in zip(edges[:-1],edges[1:])]
    tails=[sum(1 for z in vs if left <= z < right and z >= obs_z) for left,right in zip(edges[:-1],edges[1:])]
    return dict(reps=B,valid=len(vs),invalid=invalid,exceed=exceed,p=p,mcse=math.sqrt(p*(1-p)/len(vs)),observed_z=obs_z,bootstrap_z_quantiles=[vs[int(q*(len(vs)-1))] for q in (.025,.5,.95,.975,.99)],bootstrap_shift_sd=S.stdev(deltas),style=style,lag=lag,
                mean=S.mean(vs),sd=S.stdev(vs),histogram=dict(edges=edges,counts=counts,tail_counts=tails,outside=len(vs)-sum(counts)))
b,ct=estimate(X);u_parts=cluster_parts(b,False)
# Constrained model under C=0, for null-boundary score check.
R=[(y,w,x[:4]+[x[4]+x[5]]) for y,w,x in X]
br,_=estimate(R);br=br[:4]+[br[4],br[4]]
r_parts=cluster_parts(br,True)
out={'wald':{},'restricted_score':{},'baseline':ct(c,'greater',3)}
for lag,style in [(0,'rademacher'),(3,'rademacher'),(3,'gaussian')]:
    label=f'{lag}_{style}'
    for name,parts,z in [('wald',u_parts,ct(c,'greater',lag)['wald_z']),('restricted_score',r_parts,sum(r_parts[0])/math.sqrt(var(r_parts[0],lag)))]:
        res=run(parts,lag,z,20261231+lag,style);out[name][label]=res
        print(name,label,'z=',res['observed_z'],'p=',res['p'],'exceed=',res['exceed'],flush=True)
(ROOT/'results'/'methodological_bootstrap_v1.json').write_text(json.dumps(out,indent=2))
