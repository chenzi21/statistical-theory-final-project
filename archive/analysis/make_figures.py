"""Create reproducible SVG evidence charts from the saved model and chart-ready CSV."""
from pathlib import Path
import csv, json, math
from xml.sax.saxutils import escape
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'analysis'))
from build_dataset import ROOT, label

OUT=ROOT/'archive'/'graphs'
R=json.loads((ROOT/'archive'/'results'/'study_results_v1.json').read_text())
ORANGE='#C65D2E'; BLUE='#2867A5'; INK='#162B3F'; MUTED='#52657A'; GRID='#DFE6ED'
def text(x,y,s,size=22,color=INK,weight=400,anchor='start'):
    return f'<text x="{x}" y="{y}" font-family="Arial, Helvetica, sans-serif" font-size="{size}" fill="{color}" font-weight="{weight}" text-anchor="{anchor}">{escape(str(s))}</text>'
def line(x1,y1,x2,y2,color=GRID,width=1,dash=''):
    extra = ' stroke-dasharray="{}"'.format(dash) if dash else ''
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{width}"{extra}/>'
def dot(x,y,color,r=5):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>'
def save(name,w,h,parts):
    doc=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"><rect width="100%" height="100%" fill="white"/>'+''.join(parts)+'</svg>\n'
    (OUT/name).write_text(doc)

def q1():
    seq=[
        ('Preliminary 30, through 2022–23',R['q1']['chronology']['original_30_pre_2023']),
        ('Add 2023–24 to 2025–26 (33)',R['q1']['chronology']['original_33']),
        ('Add recovered 2012–13 (34)',R['q1']['chronology']['original_33_plus_2012']),
        ('Complete NBA archive (30)',R['q1']['primary'])]
    x=lambda v: 494+(v+1.0)*450/1.5
    p=[text(36,43,'Playoff-stage contrast across sample changes',30,weight=700),
       text(36,78,'Negative values favor relative defensive importance in late rounds.',19,MUTED),
       text(1080,123,'One-sided p',18,MUTED,anchor='end')]
    for v in [-1,-.75,-.5,-.25,0,.25,.5]:
        xp=x(v);p.extend([line(xp,134,xp,420,MUTED if v==0 else GRID,2 if v==0 else 1,'7 5' if v==0 else ''),text(xp,450,f'{v:.2g}' if v else '0',17,MUTED,anchor='middle')])
    for j,(name,z) in enumerate(seq):
        yp=170+75*j; c=BLUE if j<3 else INK
        if j==3:p.append(f'<rect x="26" y="{yp-28}" width="1090" height="56" rx="8" fill="#F1F5F9" fill-opacity=".7"/>')
        low,high=z['ci95'];center=x(z['effect'])
        p.extend([text(36,yp+7,name,21,weight=700 if j==3 else 400),
                  line(x(low),yp,x(high),yp,c,3),line(x(low),yp-8,x(low),yp+8,c,2),line(x(high),yp-8,x(high),yp+8,c,2),
                  dot(center,yp,c,6),text(1080,yp+7,f"{z['p']:.4f}",21,c,700 if j==3 else 400,'end')])
    p.extend([text(718,483,'Estimated D (with 95% CI)',17,MUTED,anchor='middle'),
              text(36,519,'Overlapping diagnostic fits; the complete archive is the primary sample.',18,MUTED)])
    save('q1_sample_progression_v1.svg',1140,540,p)

def fitted():
    b=R['q2']['primary']['coefficients']
    def v(y,L,k):return b['beta_'+k]+L*b['gamma_'+k]+(y-2005)/10*b['theta_'+k]
    with (OUT/'q2_fitted_coefficients_v1.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['season','early_offense','early_defense','late_offense','late_defense','series_weighted_offense','series_weighted_defense'])
        for y in range(1996,2026):w.writerow([label(y),*[f'{v(y,L,k):.9f}' for L in [0,1,.2] for k in ['o','d']]])
    def chart(name,panels,title,subtitle,summary):
        W=1200;H=620
        p=[text(42,47,title,31,weight=700),text(42,82,subtitle,19,MUTED)]
        p.extend([line(43,113,76,113,ORANGE,4),text(84,120,'Offense',20,ORANGE,700),
                  line(208,113,241,113,BLUE,4),text(249,120,'Defense',20,BLUE,700)])
        lefts=[92,665] if len(panels)==2 else [92]
        right_width=460 if len(panels)==2 else 965
        top,bottom=191,510
        for left,(L,heading) in zip(lefts,panels):
            right=left+right_width
            x=lambda y:left+(right-left)*(y-1996)/29
            y=lambda beta:bottom-(bottom-top)*beta/2.
            p.append(text(left,164,heading,22,weight=700))
            for tick in [0,.5,1,1.5,2]:
                yy=y(tick);p.extend([line(left,yy,right,yy,GRID,1.2),text(left-13,yy+6,f'{tick:g}',17,MUTED,anchor='end')])
            for year in [1996,2005,2015,2025]:
                xx=x(year);p.extend([line(xx,bottom,xx,bottom+6,MUTED),text(xx,bottom+31,label(year),17,MUTED,anchor='middle')])
            for k,c in [('o',ORANGE),('d',BLUE)]:
                a,b2=v(1996,L,k),v(2025,L,k)
                p.extend([line(x(1996),y(a),x(2025),y(b2),c,4),
                          dot(x(1996),y(a),c,5),dot(x(2025),y(b2),c,5),
                          text(x(2025)+9,y(b2)+6,f'{b2:.2f}',17,c,700)])
        p.append(text(42,580,summary,19,MUTED))
        save(name,W,H,p)
    chart('q2_coefficient_trends_v1.svg',[(0,'Early rounds'),(1,'Late rounds')],
          'Offense and defense across 30 NBA seasons','Fitted log-odds coefficient per standardized advantage unit',
          'Per decade: offense −0.205, defense −0.528. Relative offensive gain +0.323 (p = 0.0217).')
    chart('q2_coefficient_trends_overall_v1.svg',[(.2,'All playoff series — stage-weighted coefficient')],
          'Offense gains relative importance over time','Fitted coefficients averaged using 80% early and 20% late rounds (series proportions)',
          'Both associations decline. Defense declines faster. Relative offensive gain +0.323 per decade.')

def threes():
    q=R['q2']['structural']['decades']; top,bottom=133,366
    p=[text(38,43,'The three-point era',30,weight=700),text(38,77,'Mean regular-season three-point attempt share by decade',18,MUTED)]
    for t in [0,.1,.2,.3,.4]:
        y=bottom-(bottom-top)*t/.45;p.extend([line(108,y,735,y),text(92,y+6,f'{t:.0%}',17,MUTED,anchor='end')])
    for j,r in enumerate(q):
        x=198+j*205;v=r['mean_3pa_share'];y=bottom-(bottom-top)*v/.45
        p.extend([f'<rect x="{x-43}" y="{y}" width="86" height="{bottom-y}" rx="5" fill="{BLUE}"/>',text(x,y-12,f'{v:.1%}',23,BLUE,700,'middle'),
                  text(x,bottom+31,f"{r['start']}–{r['start']+10}",19,MUTED,anchor='middle')])
    p.append(text(38,436,'Descriptive context; this analysis does not identify a causal mechanism.',17,MUTED))
    save('three_point_share_v1.svg',810,456,p)
if __name__=='__main__':
    OUT.mkdir(exist_ok=True)
    q1();fitted();threes()
