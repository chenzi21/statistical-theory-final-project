"""Retrospective chronological robustness analysis; run from project root."""
from pathlib import Path
import json,hashlib
import numpy as np,pandas as pd
from scipy import stats,optimize
from scipy.special import expit
from compare_sample_windows import logistic,estimate
from run_round_importance_holdout_v1 import summarize

root=Path('data');out=Path('analysis/results')
names=['nba_team_seasons_n30_v3.csv','nba_team_seasons_test_2024_2026_v1.csv','nba_playoff_series_n30_v2.csv','nba_playoff_series_test_2024_2026_v1.csv']
paths=[root/n for n in names]
a=pd.concat([pd.read_csv(p) for p in paths[:2]],ignore_index=True)
s=pd.concat([pd.read_csv(p) for p in paths[2:]],ignore_index=True)
assert not a.duplicated(['season','team_name']).any() and len(s)==495
assert s.groupby('season').size().eq(15).all()
years=sorted(s.season.unique());assert len(years)==33 and set(years)==set(a.season)
train_years=years[:26];test_years=years[26:]
assert train_years[-1]=='2018-19' and test_years[0]=='2019-20'
for k,col in [('O','regular_season_adjusted_offensive_advantage'),('D','regular_season_adjusted_defensive_advantage')]:
 a[k]=a.groupby('season')[col].transform(lambda x:(x-x.mean())/x.std(ddof=0))
for side in 'ab':
 s=s.merge(a[['season','team_name','O','D']],left_on=['season','team_'+side],right_on=['season','team_name'],validate='many_to_one').drop(columns='team_name').rename(columns={k:k+'_'+side for k in ['O','D']})
assert len(s)==495 and s[['O_a','O_b','D_a','D_b']].notna().all().all()
s['deltaO']=s.O_a-s.O_b;s['deltaD']=s.D_a-s.D_b;s['phase']=np.where(s['round']>=3,'late','early')
train=s[s.season.isin(train_years)].copy();test=s[s.season.isin(test_years)].copy()
assert len(train)==390 and len(test)==105
def design(p):
 o=p.deltaO.to_numpy();d=p.deltaD.to_numpy();r=p['round'].to_numpy();l=r>=3
 base=np.c_[np.ones(len(p)),r==2,r==3,r==4,o,d]
 return np.c_[base,(o+d)*l],np.c_[base,o*l,d*l]
def fit(X,y,g):
 assert np.linalg.matrix_rank(X)==X.shape[1]
 A=X*(2*y-1)[:,None]; lp=optimize.linprog(np.zeros(X.shape[1]),A_ub=-np.r_[A,A.sum(axis=0)[None,:]],b_ub=np.r_[np.zeros(len(y)),-1],bounds=[(None,None)]*X.shape[1],method='highs')
 assert lp.status==2,lp.message
 return logistic(X,y,g)
x0,x1=design(train);y=train.team_a_won.to_numpy()
b0,c0=fit(x0,y,train.season);b1,c1=fit(x1,y,train.season)
L=[0,0,0,0,0,0,-1,1]
model={'split':'chronological first 26/last 7','train_seasons':train_years,'test_seasons':test_years,'input_sha256':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},'M0':b0.tolist(),'M1':b1.tolist(),'train_contrast':estimate(b1,c1,L,26,'greater')}
model['train_contrast']['se']=float(np.sqrt(np.array(L)@c1@np.array(L)))
# Persist frozen coefficients before computing test predictions.
files=[out/f'round_importance_temporal_80_20_{x}_v1.{ext}' for x,ext in [('model','json'),('predictions','csv'),('metrics','csv'),('summary','json')]]
assert not any(p.exists() for p in files)
with files[0].open('x') as f:json.dump(model,f,indent=2)
xx0,xx1=design(test);yy=test.team_a_won.to_numpy()
for m,X,b in [('M0',xx0,b0),('M1',xx1,b1)]:
 eta=X@b;test[f'p_{m}']=expit(eta);test[f'loss_{m}']=np.logaddexp(0,eta)-yy*eta
test['improvement']=test.loss_M0-test.loss_M1
rows=[summarize(test,'pooled')]+[summarize(g,k) for k,g in test.groupby('season')]+[summarize(g,k) for k,g in test.groupby('phase')]+[summarize(g,k+' '+ph) for (k,ph),g in test.groupby(['season','phase'])]
metrics=pd.DataFrame(rows);v=test.groupby('season').improvement.mean();nz=v[v!=0];nplus=int((nz>0).sum());signp=float(stats.binomtest(nplus,len(nz),.5,alternative='greater').pvalue)
summary={'pooled_improvement':float(test.improvement.mean()),'positive_seasons':nplus,'sign_test_n':len(nz),'sign_test_p':signp,'descriptive_criterion_met':bool(test.improvement.mean()>0 and nplus>=4),'test_fit':None}
try:
 bt,ct=fit(xx1,yy,test.season);summary['test_fit']=estimate(bt,ct,L,7,'greater');summary['test_fit']['se']=float(np.sqrt(np.array(L)@ct@np.array(L)))
except (AssertionError,RuntimeError,np.linalg.LinAlgError) as ex:summary['test_fit_error']=str(ex)
test.to_csv(files[1],index=False,mode='x');metrics.to_csv(files[2],index=False,mode='x')
with files[3].open('x') as f:json.dump(summary,f,indent=2)
print('training contrast',model['train_contrast']);print(metrics.to_string(index=False));print(json.dumps(summary,indent=2))
