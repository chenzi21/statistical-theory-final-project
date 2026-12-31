"""Reproduce the archived preliminary study. Python 3.10+ standard library only.
Run with --output PATH to save a new JSON result, never overwrite an existing one.
"""
import argparse, collections as C, csv, gzip, io, json, math, statistics as S
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'analysis'))
from build_dataset import ROOT, read_csv, label, check, json_new
from model import design, estimate, holm

D=ROOT/'data'
ORIGINAL={1987,1988,1989,1990,1991,1992,1994,1996,1997,1998,2000,2002,2003,2004,2006,2007,2008,2009,2010,2011,2013,2014,2015,2016,2017,2018,2019,2020,2021,2022,2023,2024,2025}
YEARS=set(range(1996,2026))
def inputs():
    teams=read_csv(D/'nba_team_seasons_1996_2026_v1.csv')
    series=read_csv(D/'nba_playoff_series_1996_2026_v1.csv')
    rows=[(y,w,x[0],x[1],int(r['round'])) for r,(y,w,x) in zip(series,design(teams,series))]
    context=read_csv(ROOT/'archive'/'data'/'historical_series_deltas_v1.csv')
    older=[(int(r['season'][:4]),int(r['team_a_won']),float(r['delta_o']),float(r['delta_d']),int(r['round'])) for r in context]
    check(C.Counter(y for y,*_ in rows)=={y:15 for y in YEARS},'wrong primary sample')
    check(C.Counter(y for y,*_ in older)=={y:15 for y in range(1985,1996)},'wrong historical context')
    return rows,older+rows,series

def pick(rows,years):
    return [r for r in rows if r[0] in years]

def fit_stage(rows,trend=False,lag=3):
    data=[]
    for y,w,o,d,r in rows:
        L=int(r>=3); T=(y-2005)/10
        x=[o,d,o*L,d*L]
        if trend:x += [o*T,d*T]
        data.append((y,w,x))
    b,c=estimate(data); contrast=[0,0,0,0,1,-1] if trend else [0,0,1,-1]
    alternative='greater' if trend else 'less'
    names=['beta_o','beta_d','gamma_o','gamma_d']+(['theta_o','theta_d'] if trend else [])
    return dict(coefficients=dict(zip(names,b)),**c(contrast,alternative,lag),
                lag_sensitivity=[c(contrast,alternative,k) for k in range(6)])

def unrestricted_stage(rows):
    data=[]
    for y,w,o,d,r in rows:
        x=[0.]*8;x[r-1]=o;x[r+3]=d
        data.append((y,w,x))
    b,c=estimate(data)
    return dict(coefficients={'offense':b[:4],'defense':b[4:]},
                **c([-.5,-.5,.5,.5,.5,.5,-.5,-.5],'less'))

def season_stage(rows):
    groups=C.defaultdict(lambda:[[],[]])
    for y,w,o,d,r in rows:groups[y][int(r>=3)].append((2*w-1)*(d-o))
    values={y:S.mean(l)-S.mean(e) for y,(e,l) in groups.items()}
    n=len(values); pos=sum(v>0 for v in values.values());ties=sum(v==0 for v in values.values()); n_eff=n-ties
    p=sum(math.comb(n_eff,j) for j in range(pos,n_eff+1))/2**n_eff
    _,c=estimate([(y,v,[1]) for y,v in values.items()],linear=True)
    return dict(season_contrasts=values,positive=pos,negative=n-pos-ties,ties=ties,
                median=S.median(values.values()),exact_sign_p_assumes_independence=p,mean_HAC=c([1]))

def calendar_variants(rows):
    """Alternative specifications of Q2; exploratory checks, not separate discoveries."""
    results={}
    for name,h in [('pooled',1),('round_baselines',4),('stage_specific_trends',2),('two_eras',2)]:
        data=[]
        for y,w,o,d,r in rows:
            t=(y-2005)/10 if name!='two_eras' else int(y>=2005)
            i=0 if h==1 else r-1 if h==4 else int(r>=3)
            x=[0.]*(h*2);x[2*i:2*i+2]=[o,d]
            x += ([v*t for v in x] if name=='stage_specific_trends' else [o*t,d*t])
            data.append((y,w,x))
        b,c=estimate(data)
        if name=='stage_specific_trends':
            for tag,v in [('early',[1,-1,0,0]),('late',[0,0,1,-1]),('late_minus_early',[-1,1,1,-1])]:
                results[tag]=dict(coefficients=b,**c([0]*4+v,'two-sided' if tag=='late_minus_early' else 'greater'))
        else:results[name]=dict(coefficients=b,**c([0]*(2*h)+[1,-1]))
    g=C.defaultdict(list)
    for y,w,o,d,r in rows:g[y].append((2*w-1)*(o-d))
    b,c=estimate([(y,S.mean(v),[1,(y-2005)/10]) for y,v in sorted(g.items())],linear=True)
    results['season_level']=dict(coefficients=b,**c([0,1]))
    return results

def shot_rates():
    out={}
    for y in sorted(YEARS):
        path=D/'raw'/f'team_game_logs_{y+1}.csv.gz'
        with gzip.open(path,'rt',encoding='utf-8-sig',newline='') as f:
            r=[v for v in csv.DictReader(f) if v['season_type']=='regular-season']
        out[y]=sum(float(v['fg3a']) for v in r)/sum(float(v['fga']) for v in r)
    return out

def structural(rows):
    rates=shot_rates(); decades=[]
    for start in (1996,2006,2016):
        r=fit_stage(pick(rows,set(range(start,start+10))))
        b=r['coefficients']; o=b['beta_o']+.2*b['gamma_o'];d=b['beta_d']+.2*b['gamma_d']
        decades.append(dict(start=start,mean_3pa_share=S.mean(rates[y] for y in range(start,start+10)),offense=o,defense=d,gap=o-d))
    associations={}
    for add_time in (False,True):
        data=[]
        for y,w,o,d,r in rows:
            L=int(r>=3); x=[o,d,o*L,d*L]; u=10*(rates[y]-.3)
            x += [o*u,d*u]
            if add_time:x += [o*(y-2005)/10,d*(y-2005)/10]
            data.append((y,w,x))
        b,c=estimate(data); associations['with_time' if add_time else 'without_time']=dict(coefficients=b,**c([0]*4+[1,-1]+([0,0] if add_time else []),'two-sided'))
    return dict(three_point_shares=rates,decades=decades,year_share_correlation=S.correlation(list(rates),list(rates.values())),associations=associations)

def main():
    rows,expanded,series=inputs()
    # Q1: only one primary sample, all 30 consecutive archival seasons.
    q1=fit_stage(rows); q1_context={}
    windows={'original_30_pre_2023':ORIGINAL-{2023,2024,2025},'original_33':ORIGINAL,
             'original_33_plus_2012':ORIGINAL|{2012},'matched_26':ORIGINAL&YEARS,
             'matched_26_plus_2012':(ORIGINAL&YEARS)|{2012},
             'archive_30_omit_2012':YEARS-{2012},'archive_pre_2023':YEARS-{2023,2024,2025},
             'archive_pre_2023_omit_2012':YEARS-{2012,2023,2024,2025},
             'archive_plus_historical_41':set(range(1985,2026))}
    for name,years in windows.items():q1_context[name]=fit_stage(pick(expanded,years))
    gaps=[]
    for row,(y,w,o,d,r) in zip(series,rows):
        if y==2012:
            gaps.append(dict(round=r,winner=row['team_a'] if w else row['team_b'],
                             loser=row['team_b'] if w else row['team_a'],
                             offense_gap=(2*w-1)*o,defense_gap=(2*w-1)*d))
    q1_extra={'unrestricted':unrestricted_stage(rows),'season_level':season_stage(rows)}
    # Q2: common time slopes, stage-specific baselines.
    q2=fit_stage(rows,True)
    q2_context=fit_stage(expanded,True)
    variants={'main':q2,**calendar_variants(rows)}
    variants_41={'main':q2_context,**calendar_variants(expanded)}
    adjusted=holm({k:v['p'] for k,v in variants.items()})
    adjusted_all=holm({**{'30_'+k:v['p'] for k,v in variants.items()},**{'41_'+k:v['p'] for k,v in variants_41.items()}})
    loos={label(y):fit_stage(pick(rows,YEARS-{y}),True) for y in sorted(YEARS)}
    blocks={}
    for k in range(5):
        omit={base+2*k+j for base in (1996,2006,2016) for j in (0,1)}
        blocks[str(k+1)]=dict(excluded=[label(y) for y in sorted(omit)],**fit_stage(pick(rows,YEARS-omit),True))
    block_holm=holm({k:v['p'] for k,v in blocks.items()})
    # Two named scientific questions; conditional, nominal because selected during exploration.
    pvals={'q1_playoff_stage':q1['p'],'q2_calendar_trend':q2['p']}
    result=dict(
        primary={'seasons':30,'series':450,'first_season':'1996-97','last_season':'2025-26'},
        q1=dict(primary=q1,chronology=q1_context,season_2012_13=gaps,sensitivity=q1_extra),
        q2=dict(primary=q2,historical_41=q2_context,variants_30=variants,variants_41=variants_41,
                variants_holm_30=adjusted,variants_holm_16=adjusted_all,leave_one_season_out=loos,
                block_exclusion=blocks,blocks_holm=block_holm,structural=structural(rows)),
        two_question_correction=dict(raw=pvals,bonferroni={k:min(1,2*p) for k,p in pvals.items()},holm=holm(pvals),
          interpretation='Nominal adjustment for the two named tests only; cannot undo data-informed hypothesis/window/model selection.'))
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path);a=parser.parse_args()
    if a.output:json_new(a.output,result)
    print(json.dumps(dict(q1=q1['p'],q2=q2['p'],historical_41=q2_context['p'],two_question_correction=result['two_question_correction']),indent=2))

if __name__=='__main__':main()
