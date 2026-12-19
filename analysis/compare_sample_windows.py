"""Compare nested audited season samples. Requires numpy, scipy, pandas.
All standard errors and p-values conditional on stated working independence assumptions.
"""
import argparse,math,json
from pathlib import Path
import numpy as np,pandas as pd
from scipy import stats,optimize,special

def exact_power(n,p,two_sided=False):
    k=np.arange(n+1); reject=np.array([stats.binomtest(int(i),n,.5,alternative='two-sided' if two_sided else 'greater').pvalue<=.05 for i in k]);return float(stats.binom.pmf(k,n,p)[reject].sum())
def diagnostics(v,years):
    v=np.asarray(v,float); years=np.array(years);pair=np.where(np.diff(years)==1)[0];rho=float(np.corrcoef(v[pair],v[pair+1])[0,1]) if len(pair)>2 else None
    nz=v[v!=0];bt=stats.binomtest(int(sum(nz>0)),len(nz),.5);ci=bt.proportion_ci();tc=stats.ttest_1samp(v,0);tci=tc.confidence_interval();w=stats.wilcoxon(v,alternative='two-sided');
    return dict(n=len(v),mean=float(v.mean()),median=float(np.median(v)),sd=float(v.std(ddof=1)),positive=int(sum(v>0)),negative=int(sum(v<0)),sign_p=bt.pvalue,sign_prop_ci_low=ci.low,sign_prop_ci_high=ci.high,wilcoxon_p=w.pvalue,t_p=tc.pvalue,mean_ci_low=tci.low,mean_ci_high=tci.high,shapiro_p=stats.shapiro(v).pvalue,skew=stats.skew(v,bias=False),adjacent_pairs=len(pair),adjacent_r=rho,sign_magnitude_r=stats.spearmanr(np.abs(v),np.sign(v)).statistic if len(set(np.sign(v)))>1 else float("nan"))
def holm(p):
    ix=np.argsort(p);return np.minimum(1,np.maximum.accumulate(np.array(p)[ix]*(len(p)-np.arange(len(p)))))[np.argsort(ix)]
def logistic(X,y,g):
    X=np.asarray(X);y=np.asarray(y);g=np.asarray(g);n,k=X.shape;G=len(set(g));
    def fg(b):
        eta=X@b;pr=special.expit(eta);return (np.logaddexp(0,eta).sum()-y@eta,X.T@(pr-y))
    fit=optimize.minimize(fg,np.zeros(k),jac=True,method='BFGS',options={'gtol':1e-7});b=fit.x
    if not fit.success and np.linalg.norm(fg(b)[1])>1e-5:raise RuntimeError(fit.message)
    p=special.expit(X@b);bread=np.linalg.inv(X.T@(X*(p*(1-p))[:,None]));scores=np.array([X[g==c].T@(y[g==c]-p[g==c]) for c in sorted(set(g))]);cov=bread@(scores.T@scores)@bread*(G/(G-1))*((n-1)/(n-k));return b,cov

def estimate(b,cov,L,G,alternative):
    L=np.array(L);d=float(L@b);se=float(np.sqrt(L@cov@L));q=stats.t.ppf(.975,G-1);t=d/se
    p=stats.t.sf(t,G-1) if alternative=='greater' else stats.t.cdf(t,G-1) if alternative=='less' else 2*stats.t.sf(abs(t),G-1)
    return dict(estimate=d,se=se,ci_low=d-q*se,ci_high=d+q*se,p=p,alternative=alternative)
def main(folder):
    diag=[];reg=[];power=[];summ=[];values=[]
    for n in (10,20,25,30):
        a=pd.read_csv(folder/f'nba_team_seasons_n{n}_v2.csv',dtype={'playoff_status':str});s=pd.read_csv(folder/f'nba_playoff_series_n{n}_v2.csv');a['year']=a.season.str[:4].astype(int);years=sorted(a.year.unique());r='regular_season_';p='playoff_';
        for name,col,sgn in [('O',r+'offensive_rating',1),('D',r+'defensive_rating',-1)]:a[name]=a.groupby('season')[col].transform(lambda x:sgn*(x-x.mean())/x.std(ddof=0))
        a['strength']=a.O+a.D;a['imbalance']=abs(a.O-a.D);q=a[a.playoff_status!='missed_playoffs'].copy();champ=q[q.playoff_status=='1'].set_index('year');other=q[q.playoff_status!='1'].groupby('year')[['O','D']].mean();
        per=pd.DataFrame({'champion_defense_minus_offense_z':champ.D-champ.O,'champion_offense_minus_peer_z':champ.O-other.O,'champion_defense_minus_peer_z':champ.D-other.D,'playoff_minus_reg_off_rating':(q[p+'offensive_rating']-q[r+'offensive_rating']).groupby(q.year).mean(),'playoff_minus_reg_def_rating':(q[p+'defensive_rating']-q[r+'defensive_rating']).groupby(q.year).mean()})
        for yr,row in per.iterrows():values.append(dict(window=n,year=yr,**row.to_dict()))
        entries=[]
        for key in per:
            d=diagnostics(per[key].values,per.index);entries.append(dict(window=n,metric=key,**d))
        for ix in ([0,1,2],[3,4]):
            adj=holm([entries[i]['sign_p'] for i in ix]);
            for i,z in zip(ix,adj):entries[i]['sign_holm_p']=z
        diag.extend(entries)
        for side in ('a','b'):
            s=s.merge(a[['season','team_name','O','D','strength','imbalance']],left_on=['season','team_'+side],right_on=['season','team_name'],validate='many_to_one').drop(columns='team_name').rename(columns={c:c+'_'+side for c in ('O','D','strength','imbalance')})
        y=s.team_a_won.to_numpy();g=s.season;do=s.O_a-s.O_b;dd=s.D_a-s.D_b;ds=s.strength_a-s.strength_b;di=s.imbalance_a-s.imbalance_b;ones=np.ones(len(s));year=s.season.str[:4].astype(int);t=(year-year.mean())/10
        # Identical deterministic orientation across all windows, with intercept included.
        X=np.column_stack([ones,do,dd]);b,c=logistic(X,y,g)
        for key,L,alt in [('offense',[0,1,0],'two-sided'),('defense',[0,0,1],'two-sided'),('defense_minus_offense',[0,-1,1],'greater')]:reg.append(dict(window=n,model='RQ2',metric=key,**estimate(b,c,L,n,alt)))
        b,c=logistic(np.column_stack([ones,ds,di]),y,g);reg.append(dict(window=n,model='RQ3',metric='imbalance_given_strength',**estimate(b,c,[0,0,1],n,'less')))
        b,c=logistic(np.column_stack([ones,do,dd,do*t,dd*t]),y,g);reg.append(dict(window=n,model='RQ4',metric='defense_minus_offense_trend_per_decade',**estimate(b,c,[0,0,0,-1,1],n,'two-sided')))
        for ptrue in (.6,.65,.7,.75,.8):power.append(dict(n=n,p=ptrue,one_sided=exact_power(n,ptrue),two_sided=exact_power(n,ptrue,True)))
        summ.append(dict(n=n,start=min(years),end=max(years),calendar_span=max(years)-min(years)+1,missing_years=' '.join(str(x) for x in range(min(years),max(years)+1) if x not in years),team_seasons=len(a),playoff_team_seasons=len(q),series=len(s),champions=len(champ)))
    for name,data in [('window_summary',summ),('season_level_diagnostics',diag),('series_regression',reg),('sign_test_power',power),('season_level_differences',values)]:
        dest=folder/(name+'_v1.csv');pd.DataFrame(data).to_csv(dest,index=False,mode='x');print(name);print(pd.DataFrame(data).round(4).to_string(index=False) if name!='season_level_differences' else str(len(data)))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('folder',type=Path);main(p.parse_args().folder)
