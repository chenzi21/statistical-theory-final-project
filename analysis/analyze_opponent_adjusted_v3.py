"""Compare raw, original standardized, adjusted, and adjusted standardized analyses.
Run from project root. Input v3 & series v2, output immutable analysis/graphs files.
Requires scipy/pandas/numpy; logistic() and estimate() from compare_sample_windows.py.
"""
from pathlib import Path
import pandas as pd,numpy as np
from scipy import stats
from compare_sample_windows import logistic,estimate,holm
import html
ROOT=Path('analysis/results'); GRAPH=Path('graphs/nba-opponent-adjusted-comparison-v1.html')
OUT={n:ROOT/f'opponent_adjusted_{n}_v1.csv' for n in ('tests','season_effects','orientation','regression')}
def main():
    for p in [*OUT.values(),GRAPH]:
        if p.exists():raise FileExistsError(p)
    a=pd.read_csv('data/nba_team_seasons_n30_v3.csv',dtype={'playoff_status':str})
    s=pd.read_csv('data/nba_playoff_series_n30_v2.csv')
    a['year']=a.season.str[:4].astype(int);p=a[a.playoff_status!='missed_playoffs'].copy()
    variants=['raw','original_z','adjusted','adjusted_z']
    # RQ1 is retrospective: standardized variant uses within-phase playoff-peer SD.
    # RQ2 keeps identical regular-season SD as denominator in both phases.
    effects=[];orientation=[];tests=[];regs=[];plotdata={}
    for variant in variants:
        adj=variant.startswith('adjusted');standard=variant.endswith('_z')
        if adj:
            ro='regular_season_adjusted_offensive_advantage';rd='regular_season_adjusted_defensive_advantage'
            po='playoffs_adjusted_offensive_advantage';pdcol='playoffs_adjusted_defensive_advantage';sgn=1
        else:
            ro='regular_season_offensive_rating';rd='regular_season_defensive_rating'
            po='playoff_offensive_rating';pdcol='playoff_defensive_rating';sgn=-1
        q=p.copy();q['O']=q[po];q['D']=sgn*q[pdcol]
        if standard:
            q['O']=q.groupby('season').O.transform(lambda x:(x-x.mean())/x.std(ddof=0))
            q['D']=q.groupby('season').D.transform(lambda x:(x-x.mean())/x.std(ddof=0))
        champ=q[q.playoff_status=='1'].set_index('year');others=q[q.playoff_status!='1'].groupby('year')[['O','D']].mean()
        deltaO=q[po]-q[ro];deltaD=sgn*(q[pdcol]-q[rd])
        if standard:
            std=a.groupby('season')[[ro,rd]].std(ddof=0)
            deltaO=deltaO/q.season.map(std[ro]);deltaD=deltaD/q.season.map(std[rd])
        q['deltaO']=deltaO;q['deltaD']=deltaD
        q['delta_orientation']=deltaO-deltaD
        per=q.groupby('year')[['deltaO','deltaD','delta_orientation']].mean()
        e=pd.DataFrame(dict(champ_offense_advantage=champ.O-others.O,champ_defense_advantage=champ.D-others.D,champ_offense_minus_defense_advantage=(champ.O-others.O)-(champ.D-others.D),playoff_offensive_change=per.deltaO,playoff_defensive_change=per.deltaD,offense_minus_defense_change=per.delta_orientation))
        plotdata[variant]=e
        for year,row in e.iterrows():effects.append(dict(variant=variant,year=year,**row.to_dict()))
        # Direct orientation is meaningful for adjusted measures relative to common baseline.
        if adj:
            q['regular_orientation']=q[ro]-q[rd];q['playoff_orientation']=q[po]-q[pdcol]
            if standard:
                q['regular_orientation']=(q[ro]-q.season.map(a.groupby('season')[ro].mean()))/q.season.map(std[ro])-(q[rd]-q.season.map(a.groupby('season')[rd].mean()))/q.season.map(std[rd])
                q['playoff_orientation']=q.regular_orientation+q.delta_orientation
            for row in q.itertuples():orientation.append(dict(variant=variant,season=row.season,team=row.team_name,status=row.playoff_status,regular_orientation=row.regular_orientation,playoff_orientation=row.playoff_orientation,delta_orientation=row.delta_orientation))
        for subset,mask in [('full',np.ones(len(e),bool)),('even',e.index%2==0),('odd',e.index%2==1)]:
            er=e.loc[mask]
            for metric in e.columns:
                x=er[metric].values;n=len(x);pos=int(sum(x>0));neg=int(sum(x<0));bt=stats.binomtest(pos,pos+neg);tt=stats.ttest_1samp(x,0);ci=tt.confidence_interval()
                tests.append(dict(variant=variant,subset=subset,metric=metric,n=n,mean=x.mean(),median=np.median(x),positive=pos,negative=neg,zeros=n-pos-neg,sign_p=bt.pvalue,t_p=tt.pvalue,mean_ci_low=ci.low,mean_ci_high=ci.high,shapiro_p=stats.shapiro(x).pvalue,skewness=stats.skew(x,bias=False)))
        # Main analysis: series prediction from regular-season ratings only; direct raw adjusted
        # rating differences and standardized sensitivity, preserving previous logistic model.
        b=a[['season','team_name',ro,rd]].copy();b['O']=b[ro];b['D']=sgn*b[rd]
        if standard:
            for col in ('O','D'):b[col]=b.groupby('season')[col].transform(lambda x:(x-x.mean())/x.std(ddof=0))
        m=s.copy()
        for side in ('a','b'):
            m=m.merge(b[['season','team_name','O','D']],left_on=['season','team_'+side],right_on=['season','team_name'],validate='many_to_one').drop(columns='team_name').rename(columns={'O':'O_'+side,'D':'D_'+side})
        for subset,mm in [('full',m),('even',m[m.season.str[:4].astype(int)%2==0]),('odd',m[m.season.str[:4].astype(int)%2==1])]:
            X=np.column_stack([np.ones(len(mm)),mm.O_a-mm.O_b,mm.D_a-mm.D_b]);y=mm.team_a_won.to_numpy();g=mm.season;n=g.nunique()
            beta,cov=logistic(X,y,g)
            for metric,L,alt in [('offense',[0,1,0],'two-sided'),('defense',[0,0,1],'two-sided'),('defense_minus_offense',[0,-1,1],'less')]:regs.append(dict(variant=variant,subset=subset,metric=metric,seasons=n,series=len(mm),**estimate(beta,cov,L,n,alt)))
    tests=pd.DataFrame(tests)
    # Holm within the 3 pre-existing RQ1 primary comparisons per variant & subset.
    for (var,sub),grp in tests.groupby(['variant','subset']):
        ix=grp.index[grp.metric.str.startswith('champ_')]
        tests.loc[ix,'sign_holm_p']=holm(tests.loc[ix,'sign_p'].to_numpy())
        tests.loc[ix,'t_holm_p']=holm(tests.loc[ix,'t_p'].to_numpy())
    # Other two changes are descriptive, not substituted for the RQ2 contrast.
    pd.DataFrame(effects).to_csv(OUT['season_effects'],index=False,mode='x')
    pd.DataFrame(orientation).to_csv(OUT['orientation'],index=False,mode='x')
    tests.to_csv(OUT['tests'],index=False,mode='x')
    pd.DataFrame(regs).to_csv(OUT['regression'],index=False,mode='x')
    # Static self-contained SVG plots, identical scales per raw/adjusted pair.
    def scatter(title,e,x,y,limit):
        w,h=370,340;lo=46;hi=310;top=15;bot=279
        X=lambda v:lo+(v+limit)/(2*limit)*(hi-lo);Y=lambda v:bot-(v+limit)/(2*limit)*(bot-top)
        shapes=[f'<rect x="{lo}" y="{top}" width="{hi-lo}" height="{bot-top}" fill="#f8fafc" stroke="#94a3b8"/>']
        for t in np.linspace(-limit,limit,5):
            shapes += [f'<path d="M{X(t)} {top} V{bot} M{lo} {Y(t)} H{hi}" stroke="#cbd5e1" opacity=".8"/>',f'<text x="{X(t)}" y="{bot+17}" text-anchor="middle">{t:g}</text>',f'<text x="{lo-7}" y="{Y(t)+3}" text-anchor="end">{t:g}</text>']
        shapes += [f'<path d="M{X(0)} {top} V{bot} M{lo} {Y(0)} H{hi}" stroke="#334155" stroke-width="1.5"/>',f'<path d="M{lo} {bot} L{hi} {top}" stroke="#64748b" stroke-dasharray="5 4"/>']
        for yr,r in e.iterrows():
            xx,yy=r[x],r[y];color='#15803d' if xx>0 and yy>0 else '#b45309' if xx>0 else '#2563eb' if yy>0 else '#7e22ce'
            shapes.append(f'<circle cx="{X(xx):.2f}" cy="{Y(yy):.2f}" r="4.4" fill="{color}" stroke="white" stroke-width=".6"><title>{yr}–{str(yr+1)[-2:]}: offense {xx:+.3f}, defense {yy:+.3f}</title></circle>')
        shapes += [f'<text x="{(lo+hi)/2}" y="323" text-anchor="middle">Offense (points / 100 possessions)</text>',f'<text transform="translate(10 147) rotate(-90)" text-anchor="middle">Defense (points / 100 possessions)</text>']
        return '<section><h3>'+html.escape(title)+'</h3><svg viewBox="0 0 370 340" role="img" aria-label="'+html.escape(title)+'">'+'\n'.join(shapes)+'</svg></section>'
    panels=[]
    for title,x,y in [('Champion advantage over peers','champ_offense_advantage','champ_defense_advantage'),('Playoff-minus-regular change','playoff_offensive_change','playoff_defensive_change')]:
        mx=max(abs(plotdata[v][[x,y]].to_numpy()).max() for v in ('raw','adjusted'));limit=float(np.ceil(mx/2)*2)
        panels.append('<h2>'+title+'</h2><div class="grid">'+scatter('Original, unadjusted',plotdata['raw'],x,y,limit)+scatter('Opponent-adjusted',plotdata['adjusted'],x,y,limit)+'</div>')
    doc='''<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>NBA opponent-adjusted performance</title><style>body{max-width:1100px;margin:32px auto;padding:0 20px;font:16px system-ui;color:#172033;background:#fff}h1{font-size:28px}h2{font-size:20px;margin:32px 0 0}h3{font-size:16px;margin:10px 0}p{line-height:1.5;color:#475569}.grid{display:grid;grid-template-columns:1fr 1fr;gap:14px}section{border:1px solid #e2e8f0;border-radius:10px;padding:10px}svg{width:100%;font:10px system-ui;fill:#334155}@media(max-width:650px){.grid{grid-template-columns:1fr}}</style></head><body><h1>NBA performance: opponent adjustment</h1><p>30 audited seasons (1987–88 to 2022–23, six gaps). Each point is one season. Positive means better performance; dashed line shows equal offense and defense. Identical axis scales within each pair. Hover over points for seasonal values.</p><p>Quadrants: <b style="color:#15803d">both positive</b> · <b style="color:#b45309">offense positive only</b> · <b style="color:#2563eb">defense positive only</b> · <b style="color:#7e22ce">both negative</b>.</p>'''+''.join(panels)+'</body></html>'
    with GRAPH.open('x') as f:f.write(doc)
    print(tests[(tests.subset=='full')&tests.variant.isin(['raw','original_z','adjusted','adjusted_z'])][['variant','metric','mean','median','positive','negative','sign_p','t_p','shapiro_p']].to_string(index=False))
    print(pd.DataFrame(regs).query("subset=='full'").to_string(index=False))
if __name__=='__main__':main()
