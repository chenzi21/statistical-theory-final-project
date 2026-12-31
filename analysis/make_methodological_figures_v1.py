"""Render supplementary charts from the versioned numerical results (stdlib only)."""
import json
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
R = ROOT / "results"
G = ROOT / "graphs"
reliability = json.loads((R / "methodological_reliability_v1.json").read_text())
components = json.loads((R / "methodological_components_v1.json").read_text())
bootstrap = json.loads((R / "methodological_bootstrap_v1.json").read_text())
primary = json.loads((R / "era_shift_robustness_v1.json").read_text())["standardized"]["main"]
INK, MUTED, GRID = "#142337", "#53657B", "#E2E8F0"
ORANGE, BLUE, TEAL, RED = "#D97706", "#2563EB", "#0D9488", "#C52836"
TRAD, MOD = "#94A3B8", "#2563EB"

class Figure:
    def __init__(self, title, desc, h):
        self.h = h
        self.s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="{h}" viewBox="0 0 1000 {h}" role="img" aria-labelledby="title desc">',
                  f'<title id="title">{escape(title)}</title><desc id="desc">{escape(desc)}</desc>',
                  f'<rect width="1000" height="{h}" fill="#FFFFFF" rx="18"/>']
    def text(self, x, y, t, size=20, color=INK, weight=400, anchor="start"):
        self.s.append(f'<text x="{x}" y="{y}" font-family="Arial, sans-serif" font-size="{size}" fill="{color}" font-weight="{weight}" text-anchor="{anchor}">{escape(str(t))}</text>')
    def line(self, x1, y1, x2, y2, color=GRID, width=1, dash=""):
        dash = f' stroke-dasharray="{dash}"' if dash else ""
        self.s.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{width}"{dash}/>')
    def rect(self, x, y, w, h, fill, rx=0, opacity=1):
        if h > 0 and w > 0:
            self.s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" rx="{rx}" opacity="{opacity}"/>')
    def dot(self, x, y, color):
        self.s.append(f'<circle cx="{x}" cy="{y}" r="6" fill="{color}" stroke="#fff" stroke-width="2"/>')
    def legend(self,x,y, entries):
        for label,color in entries:
            self.rect(x,y-14,16,16,color,3)
            self.text(x+23,y,label,17,MUTED)
            x+=23+len(label)*9+25
    def end(self, name):
        (G/name).write_text("\n".join(self.s+["</svg>"])+"\n", encoding="utf-8")

def reliability_figure():
    f=Figure("Regular-season strength reliability across NBA eras",
             "Average across 1000 random game splits per season: offense 0.764 to 0.756, defense 0.760 to 0.679. Relative decline -0.072, p=0.00025. Lower panel shows the estimate at 20, 100, 250, 500 and 1000 splits.", 820)
    f.text(48,52,"Defensive advantage became less stable",36,weight=700)
    f.text(48,85,"30 seasons · all NBA teams · 1,000 randomized splits per season",20,MUTED)
    f.legend(116,132,[("Offense",ORANGE),("Defense",BLUE)])
    top,bottom,left,right=158,418,116,920
    for tick in (0,.25,.5,.75,1):
        y=bottom-(bottom-top)*tick
        f.line(left,y,right,y)
        f.text(left-12,y+6,f"{tick:.2f}",16,MUTED,anchor="end")
    f.text(left,151,"Mean Pearson correlation",15,MUTED)
    data=reliability["summary"]["1000"]
    for x,era,subtitle,key in [(325,"TRADITIONAL","1996–97 to 2012–13","traditional"),(714,"MODERN","2013–14 to 2025–26","modern")]:
        for offset,k,color in [(-65,"offense",ORANGE),(7,"defense",BLUE)]:
            v=data[k][key]; y=bottom-(bottom-top)*v
            f.rect(x+offset,y,58,bottom-y,color,4)
            f.text(x+offset+29,y-12,f"{v:.3f}",20,color,700,"middle")
        f.text(x,447,era,18,INK,700,"middle")
        f.text(x,470,subtitle,15,MUTED,anchor="middle")
    f.rect(48,486,904,48,"#EEF4FF",10)
    e=data["defense_minus_offense"]["change"]
    f.text(67,516,f"Relative defensive reliability change: {e['effect']:+.3f}",21,INK,700)
    f.text(931,516,f"Two-sided p = {e['p']:.5f}",20,INK,700,"end")
    f.text(48,569,"Randomization convergence",25,weight=700)
    f.text(48,593,"Change in (defense correlation − offense correlation), modern minus traditional",16,MUTED)
    left,right,top,bottom=116,920,616,740
    def y(v): return bottom-(v+.080)/.015*(bottom-top)
    for t in (-.080,-.075,-.070,-.065):
        f.line(left,y(t),right,y(t))
        f.text(left-12,y(t)+5,f"{t:.3f}",14,MUTED,anchor="end")
    items=sorted((int(n),v["defense_minus_offense"]["change"]["effect"]) for n,v in reliability["summary"].items())
    points=[(left+35+i*(right-left-70)/(len(items)-1),y(v),n) for i,(n,v) in enumerate(items)]
    for a,b in zip(points,points[1:]): f.line(a[0],a[1],b[0],b[1],BLUE,3)
    for x,yy,n in points:
        f.dot(x,yy,BLUE);f.text(x,764,str(n),16,MUTED,anchor="middle")
    f.text(518,790,"Random splits per season (checkpoints)",16,MUTED,anchor="middle")
    f.text(48,812,"30 season-level observations; repeated splits reduce simulation error, not sampling uncertainty.",13,MUTED)
    f.end("methodological_reliability_v1.svg")

def components_figure():
    f=Figure("Defensive scoring decomposition and exclusion sensitivity",
             "Stage-weighted standardized coefficients, traditional and modern. Offense 1.174 to 1.139; volume 0.564 to 0.371; conversion 0.726 to 0.270; other defense 1.088 to 0.555. Excluding conversion: offense 0.988 to 1.124 and defense 0.998 to 0.433; p=0.000445.",900)
    f.text(48,52,"The era shift survives removing 3PT conversion",33,weight=700)
    f.text(48,85,"30 seasons · 450 playoff series · fixed era boundary and stage effects",20,MUTED)
    f.text(48,125,"A. Separate defensive components",24,weight=700)
    f.legend(116,155,[("Traditional",TRAD),("Modern",MOD)])
    left,right,top,bottom=116,920,185,405
    def y(v):return bottom-(bottom-top)*v/1.4
    for t in (0,.4,.8,1.2):
        f.line(left,y(t),right,y(t));f.text(left-12,y(t)+5,f"{t:.1f}",16,MUTED,anchor="end")
    v=components["three_defensive_components_std"]
    labels=[("Offense",""),("3PT volume","defense"),("3PT conversion","defense"),("Other","defense")]
    for i,(a,b) in enumerate(labels):
        x=215+i*201
        for off,key,color in [(-56,"traditional",TRAD),(6,"modern",MOD)]:
            z=v[key][i]; yy=y(z);f.rect(x+off,yy,50,bottom-yy,color,3)
            f.text(x+off+25,yy-8,f"{z:.3f}",17,INK,700,"middle")
        f.text(x,431,a,17,INK,700,"middle")
        if b:f.text(x,451,b,16,MUTED,anchor="middle")
    f.line(48,474,952,474)
    f.text(48,510,"B. Refit with three-point conversion removed",24,weight=700)
    f.legend(116,541,[("Offense",ORANGE),("Defense excluding 3PT conversion",BLUE)])
    top,bottom=565,765
    def y(v):return bottom-(bottom-top)*v/1.3
    for t in (0,.4,.8,1.2):
        f.line(left,y(t),right,y(t));f.text(left-12,y(t)+5,f"{t:.1f}",16,MUTED,anchor="end")
    v=components["exclude_conversion_std"]
    for x,key,label in [(325,"traditional","TRADITIONAL"),(714,"modern","MODERN")]:
        for j,color,off in [(0,ORANGE,-65),(1,BLUE,7)]:
            z=v[key][j];yy=y(z);f.rect(x+off,yy,58,bottom-yy,color,3)
            f.text(x+off+29,yy-8,f"{z:.3f}",20,color,700,"middle")
        f.text(x,791,label,18,INK,700,"middle")
    r=v["offense_minus_component_changes"][0]
    f.rect(48,807,904,52,"#EEF4FF",10)
    f.text(65,839,f"Original p = {primary['p']:.6f}",20,INK,700)
    f.text(935,839,f"Excluding conversion p = {r['p']:.6f}",20,INK,700,"end")
    f.text(48,884,"Stage-weighted standardized log-odds coefficients (80% early / 20% late); not probabilities.",14,MUTED)
    f.end("methodological_defense_components_v1.svg")

def bootstrap_figure():
    f=Figure("Empirical distributions of bootstrap Wald statistics",
             "50,000 draws each: independent season-cluster weights, observed Z=2.653, 451 exceedances, p=0.00904; dependent Bartlett lag-3 weights, observed Z=3.136, 140 exceedances, p=0.00282. Both histogram axes identical.",960)
    f.text(48,52,"The observed statistic falls deep in the right tail",32,weight=700)
    f.text(48,85,"Wild score bootstrap · 50,000 draws per specification · empirical counts",20,MUTED)
    for y0,label,key,color in [(110,"A. Independent season-cluster weights","0_rademacher",BLUE),(520,"B. Dependent weights · Bartlett lag 3","3_rademacher",TEAL)]:
        m=bootstrap["wald"][key];hist=m["histogram"]
        f.text(48,y0+24,label,25,weight=700)
        f.text(48,y0+55,f"Observed Z = {m['observed_z']:.3f}",21,INK,700)
        f.text(952,y0+55,f"One-sided p = {m['p']:.5f}",21,INK,700,"end")
        left,right,top,bottom=116,920,y0+91,y0+305
        def x(z):return left+(z+6)*(right-left)/12
        def y(n):return bottom-n/5000*(bottom-top)
        f.text(left,top-10,"Frequency",15,MUTED)
        cut=x(m["observed_z"])
        f.rect(cut,top,right-cut,bottom-top,RED,opacity=.07)
        for n in (0,2500,5000):
            f.line(left,y(n),right,y(n));f.text(left-12,y(n)+6,f"{n:,}",16,MUTED,anchor="end")
        for i,(a,b) in enumerate(zip(hist["edges"],hist["edges"][1:])):
            n=hist["counts"][i]
            # Uniform-width histogram; shade the exact rejection region separately.
            f.rect(x(a)+.6,y(n),x(b)-x(a)-1.2,bottom-y(n),RED if a>=m["observed_z"] else color)
        f.line(cut,top-3,cut,bottom,RED,2,"6 5")
        f.text(cut+8,top+16,"Observed Z",15,RED,700)
        f.line(left,bottom,right,bottom,MUTED,1)
        for z in range(-6,7,2):
            f.text(x(z),bottom+23,str(z),16,MUTED,anchor="middle")
        f.text(518,bottom+48,"Bootstrap Wald statistic",16,MUTED,anchor="middle")
        f.text(48,bottom+78,f"{m['exceed']:,} of {m['valid']:,} simulated statistics ≥ observed.",18,INK,700)
    f.text(48,927,"Red shading marks the rejection tail; p uses exact draw counts, not the histogram bins.",15,MUTED)
    f.text(48,949,"Lag 0 uses clustered SE; lag 3 uses HAC SE. Both histogram scales are identical.",15,MUTED)
    f.end("methodological_bootstrap_v1.svg")

if __name__=="__main__":
    reliability_figure()
    components_figure()
    bootstrap_figure()
