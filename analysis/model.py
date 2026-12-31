"""Intercept-free logistic MLE and season-aggregated Newey-West inference."""
import math
import collections as C
import statistics as stats
import itertools
from build_dataset import check

def design(teams,series):
    groups=C.defaultdict(list)
    for t in teams: groups[t['season']].append(t)
    z={}
    for season,rows in groups.items():
        check(len(set(r['team_name'] for r in rows))==len(rows),'duplicate team-season')
        fields=('regular_season_adjusted_offensive_advantage','regular_season_adjusted_defensive_advantage')
        vals=[[float(r[f]) for r in rows] for f in fields]
        mu=[stats.mean(v) for v in vals];sd=[stats.pstdev(v) for v in vals]
        check(min(sd)>0,'zero SD')
        for i,t in enumerate(rows): z[season,t['team_name']]=[(v[i]-m)/s for v,m,s in zip(vals,mu,sd)]
    data=[]
    for s in series:
        season=s['season'];r=int(s['round'])
        check(str(s['team_a_id'])<str(s['team_b_id']),'series team A orientation changed')
        a=z[season,s['team_a']];b=z[season,s['team_b']]
        o,d=[x-y for x,y in zip(a,b)];L=int(r>=3)
        data.append((int(season[:4]),int(s['team_a_won']),[o,d,o*L,d*L]))
    return data


def dot(x,y):return sum(a*b for a,b in zip(x,y))


def sigmoid(x):
    return 1/(1+math.exp(-x)) if x>=0 else math.exp(x)/(1+math.exp(x))


def solve(A,b):
    m=[list(r)+[v] for r,v in zip(A,b)];n=len(b)
    for i in range(n):
        k=max(range(i,n),key=lambda j:abs(m[j][i]));m[i],m[k]=m[k],m[i]
        fac=m[i][i];check(abs(fac)>1e-12,'singular information matrix')
        m[i]=[x/fac for x in m[i]]
        for j in range(n):
            if j!=i:
                fac=m[j][i];m[j]=[x-fac*y for x,y in zip(m[j],m[i])]
    return [r[-1] for r in m]


def objective(data,b):
    out=0.
    for _,y,x in data:
        eta=dot(x,b)
        out+=max(eta,0)+math.log1p(math.exp(-abs(eta)))-y*eta
    return out


def hessian_scores(data,b):
    H=[[0.]*len(b) for _ in b]; scores=C.defaultdict(lambda:[0.]*len(b))
    for year,y,x in data:
        p=sigmoid(dot(x,b))
        for i in range(len(b)):
            scores[year][i]+=x[i]*(y-p)
            for j in range(len(b)):H[i][j]+=x[i]*x[j]*p*(1-p)
    return H,scores


def t_cdf(x,df):
    # Stable fixed-grid Simpson integration, adequate for 1e-8-scale precision here.
    if x==0:return .5
    u=abs(x)
    coef=math.exp(math.lgamma((df+1)/2)-math.lgamma(df/2))/math.sqrt(df*math.pi)
    density=lambda q:coef*(1+q*q/df)**(-(df+1)/2)
    n=8192;h=u/n
    integral=h/3*(density(0)+density(u)+4*sum(density(i*h) for i in range(1,n,2))+
                  2*sum(density(i*h) for i in range(2,n,2)))
    return max(0.,min(1.,.5+math.copysign(integral,x)))


def estimate(data, linear=False):
    """Return coefficients and a function computing contrasts with season HAC SEs."""
    k=len(data[0][2]); b=[0.]*k
    if linear:
        H=[[sum(x[i]*x[j] for _,_,x in data) for j in range(k)] for i in range(k)]
        b=solve(H,[sum(w*x[i] for _,w,x in data) for i in range(k)])
        S=C.defaultdict(lambda:[0.]*k)
        for y,w,x in data:
            for i,v in enumerate(x):
                S[y][i]+=v*(w-dot(x,b))
    else:
        for _ in range(100):
            H,S=hessian_scores(data,b)
            grad=[sum(v[i] for v in S.values()) for i in range(k)]
            if max(map(abs,grad))<1e-8:break
            step=solve(H,grad); old=objective(data,b); scale=1.
            while scale>1e-8:
                nxt=[v+scale*d for v,d in zip(b,step)]
                if objective(data,nxt)<=old+1e-11:break
                scale/=2
            check(scale>1e-8,'line search failed')
            b=nxt
        else:raise ArithmeticError('convergence')
    n=len(data); g=len(S)
    def contrast(c, alternative='greater', lag=3):
        a=solve(H,c); u={y:dot(a,v) for y,v in S.items()}
        variance=sum(v*v for v in u.values())+sum(
            2*(1-(j-i)/(lag+1))*u[i]*u[j]
            for i,j in itertools.combinations(sorted(u),2) if 1<=j-i<=lag)
        se=math.sqrt(variance*g/(g-1)*(n-1)/(n-k)); v=dot(b,c); z=v/se
        p_less=.5*math.erfc(-z/math.sqrt(2))
        p_greater=.5*math.erfc(z/math.sqrt(2))
        p={'greater':p_greater,'less':p_less,'two-sided':2*min(p_less,p_greater)}[alternative]
        t_less=t_cdf(z,g-1); p_t={'greater':1-t_less,'less':t_less,'two-sided':2*min(t_less,1-t_less)}[alternative]
        return dict(effect=v,se=se,wald_z=z,ci95=[v-1.959963984540054*se,v+1.959963984540054*se],
                    p=p,p_t_sensitivity=p_t,n=n,seasons=g,lag=lag,alternative=alternative)
    return b,contrast

def holm(tests):
    """Return Holm-adjusted p values with the same keys, for any dependence."""
    ans={}; high=0
    for i,(key,p) in enumerate(sorted(tests.items(),key=lambda item:item[1])):
        high=max(high,min(1,(len(tests)-i)*p)); ans[key]=high
    return ans
