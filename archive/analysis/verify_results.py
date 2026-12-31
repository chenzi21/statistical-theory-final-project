"""Run the analysis independently and compare all numbers against the committed JSON."""
import json, math, subprocess, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'analysis'))
from build_dataset import ROOT

def compare(a,b,where=''):
    if isinstance(a,dict):
        assert a.keys()==b.keys(),where
        for k in a:compare(a[k],b[k],where+'/'+k)
    elif isinstance(a,list):
        assert len(a)==len(b),where
        for i,(u,v) in enumerate(zip(a,b)):compare(u,v,where+'/'+str(i))
    elif isinstance(a,float):
        assert math.isclose(a,b,rel_tol=1e-8,abs_tol=1e-10),(where,a,b)
    else:assert a==b,(where,a,b)

def main():
    old=json.loads((ROOT/'archive'/'results'/'study_results_v1.json').read_text())
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/'results.json'
        subprocess.run([sys.executable,str(ROOT/'archive'/'analysis'/'run_analysis.py'),'--output',str(p)],check=True)
        compare(old,json.loads(p.read_text()))
    assert math.isclose(old['q1']['primary']['p'],.20388830246456285,abs_tol=1e-9)
    assert math.isclose(old['q2']['primary']['p'],.021655069498874396,abs_tol=1e-9)
    print('Verified all saved statistical results.')
if __name__=='__main__':main()
