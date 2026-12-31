"""Read-only era-model sensitivity audit on archived data at commit 0fca800."""
import sys,math,json,statistics as S,collections as C
from pathlib import Path
from build_dataset import read_csv,ROOT
from model import design,estimate,holm
TEAMS=read_csv(ROOT/'data'/'nba_team_seasons_1996_2026_v1.csv')
SERIES=read_csv(ROOT/'data'/'nba_playoff_series_1996_2026_v1.csv')
Z=[(y,w,x[0],x[1],int(s['round'])) for s,(y,w,x) in zip(SERIES,design(TEAMS,SERIES))]
fields=['regular_season_adjusted_offensive_advantage','regular_season_adjusted_defensive_advantage']
t={(r['season'],r['team_name']):[float(r[f]) for f in fields] for r in TEAMS}
RAW=[(int(s['season'][:4]),int(s['team_a_won']),*[a-b for a,b in zip(t[s['season'],s['team_a']],t[s['season'],s['team_b']])],int(s['round'])) for s in SERIES]
years=range(1996,2026)
assert len(Z)==450 and C.Counter(y for y,*_ in Z)=={y:15 for y in years}
def fit(rows,breakpoint=2013,lag=3):
    data=[(y,w,[o,d,o*int(r>=3),d*int(r>=3),o*int(y>=breakpoint),d*int(y>=breakpoint)]) for y,w,o,d,r in rows]
    b,c=estimate(data)
    def get(v,alt='greater',lag=lag):return c(v,alt,lag)
    res=get([0,0,0,0,1,-1])
    res.update(coefficients=b,traditional=[b[0]+.2*b[2],b[1]+.2*b[3]],modern=[b[0]+.2*b[2]+b[4],b[1]+.2*b[3]+b[5]],
               offense_change=get([0,0,0,0,1,0],'two-sided'),defense_change=get([0,0,0,0,0,1],'two-sided'))
    return res
def compact(r):
    return {k:r[k] for k in ['effect','se','p','p_t_sensitivity','ci95','n','seasons']}
def omit(rows,ys):return [r for r in rows if r[0] not in ys]
def tests(rows):
    main=fit(rows)
    loo={str(y):compact(fit(omit(rows,{y}))) for y in years}
    blocks={}
    for k in range(5):
        yset={base+2*k+j for base in (1996,2006,2016) for j in (0,1)}
        blocks[str(k+1)]={'omitted':sorted(yset),**compact(fit(omit(rows,yset)))}
    contiguous={str(y):compact(fit(omit(rows,set(range(y,y+3))))) for y in range(1996,2024)}
    breakpoint={str(y):compact(fit(rows,y)) for y in range(2011,2016)}
    lag={str(k):compact(fit(rows,lag=k)) for k in range(6)}
    return dict(main=main,leave_one_out=loo,decade_blocks=blocks,contiguous_3_year_blocks=contiguous,breakpoints=breakpoint,lags=lag)
if __name__=='__main__':
    res={'archive_commit':'0fca8006a14ea514bfe6f20241cdddcd99103f6f','primary_fixed_breakpoint':2013,
         'standardized':tests(Z),'common_raw_units':tests(RAW)}
    out=ROOT/'results'/'era_shift_robustness_v1.json'
    out.write_text(json.dumps(res,indent=2)+'\n')
    for name,sub in [('standardized',res['standardized']),('common_raw_units',res['common_raw_units'])]:
        print(name)
        print('MAIN',sub['main'])
        for key in ['leave_one_out','contiguous_3_year_blocks','decade_blocks','breakpoints','lags']:
            vals=sub[key]; v=list(vals.values())
            print(key,'positive',sum(r['effect']>0 for r in v),'significant',sum(r['p']<.05 for r in v),'n=',len(v),'effects',min(r['effect'] for r in v),max(r['effect'] for r in v),'p',min(r['p'] for r in v),max(r['p'] for r in v))
            if key in ('decade_blocks','breakpoints','lags'): print([(k,round(r['effect'],5),round(r['p'],6)) for k,r in vals.items()])
            else: print('worst', max(vals.items(),key=lambda kv:kv[1]['p']))
