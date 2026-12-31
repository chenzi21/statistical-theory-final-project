"""Render the frozen playoff era coefficients; no fitting or data modification."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
m = json.loads((ROOT / "results/era_shift_robustness_v1.json").read_text())["standardized"]["main"]
a, b = m["traditional"], m["modern"]
def y(v):
    return 480 - 255 * v
orange, blue, dark, gray = "#D97706", "#2563EB", "#142337", "#53657B"
x1, x2 = 255, 700
s = [
    '<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="640" viewBox="0 0 1000 640" role="img" aria-labelledby="title desc">',
    '<title id="title">Defense loses relative importance in the modern NBA playoffs</title>',
    '<desc id="desc">Stage-weighted standardized logistic coefficients in traditional and modern eras. Offense changes from 1.196 to 1.142, defense from 1.352 to 0.543. Contrast 0.755, p=0.000857.</desc>',
    '<rect width="1000" height="640" fill="#FFFFFF" rx="18"/>',
]
def txt(x, y, t, size=22, color=dark, weight=400, anchor="start"):
    s.append(f'<text x="{x}" y="{y}" font-family="Arial, sans-serif" font-size="{size}" fill="{color}" font-weight="{weight}" text-anchor="{anchor}">{t}</text>')
def line(xa, ya, xb, yb, color, w=2, dash=""):
    s.append(f'<line x1="{xa}" y1="{ya}" x2="{xb}" y2="{yb}" stroke="{color}" stroke-width="{w}" stroke-linecap="round"{dash}/>')
txt(48,53,"Defense loses relative importance",36,weight=700)
txt(48,87,"NBA playoffs · 30 seasons · stage-adjusted logistic regression",20,gray)
for tick in (0,0.5,1.0,1.5):
    yy=y(tick)
    line(108,yy,850,yy,"#E2E8F0",1)
    txt(94,yy+6,f"{tick:.1f}",17,gray,anchor="end")
txt(108,113,"Log-odds coefficient per standardized unit",16,gray)
for i,color,label in ((0,orange,"Offense"),(1,blue,"Defense")):
    line(x1,y(a[i]),x2,y(b[i]),color,5)
    for xx,v in ((x1,a[i]),(x2,b[i])):
        s.append(f'<circle cx="{xx}" cy="{y(v)}" r="8" fill="{color}" stroke="#fff" stroke-width="2"/>')
    # Direct labels on either side; values at start and end.
    txt(x1-16,y(a[i])+5,f"{a[i]:.3f}",23,color,700,"end")
    txt(x2+18,y(b[i])-2,f"{label}  {b[i]:.3f}",22,color,700)
    txt(x2+18,y(b[i])+23,f"{b[i]-a[i]:+.3f} change",17,color)
for xx,era,yr in ((x1,"TRADITIONAL","1996–97 to 2012–13"),(x2,"MODERN","2013–14 to 2025–26")):
    txt(xx,510,era,19,dark,700,"middle")
    txt(xx,535,yr,16,gray,anchor="middle")
s.append('<rect x="48" y="555" width="904" height="55" rx="12" fill="#EEF4FF"/>')
txt(68,590,f"Relative shift  +{m['effect']:.3f}",24,dark,700)
txt(928,590,f"One-sided p = {m['p']:.6f}",22,dark,700,"end")
txt(48,630,"Series-count-weighted stage coefficients (80% early / 20% late), not annual estimates.",14,gray)
s.append("</svg>")
out = ROOT / "graphs/era_shift_coefficients_v1.svg"
out.parent.mkdir(exist_ok=True)
out.write_text("\n".join(s)+"\n",encoding="utf-8")
