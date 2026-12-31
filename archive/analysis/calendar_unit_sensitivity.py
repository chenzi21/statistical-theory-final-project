"""Sensitivity of Q2 to time units and discrete equal-length calendar blocks.
Continuous recoding is only a change in units; discrete blocks change the model.
The input sample, early/late effects, HAC lag and alternative stay fixed.
"""
import argparse
from pathlib import Path
import json
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'analysis'))
from build_dataset import ROOT, json_new
from run_analysis import inputs
from model import estimate

def fit(rows,unit,grouped):
    data=[]
    for y,w,o,d,r in rows:
        l=int(r>=3)
        t=(y-1996)//unit if grouped else (y-2005)/unit
        data.append((y,w,[o,d,o*l,d*l,o*t,d*t]))
    b,c=estimate(data)
    result=c([0,0,0,0,1,-1])
    return dict(unit_years=unit,discrete_blocks=grouped,theta_o=b[4],theta_d=b[5],
                contrast_per_decade=result['effect']*10/unit,
                two_question_bonferroni=min(1,2*result['p']),**result)
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    rows,_,_=inputs()
    results={'continuous':[fit(rows,u,False) for u in [10,5,3,1]],
             'discrete':[fit(rows,u,True) for u in [10,5,3]],
             'interpretation':'Exploratory time-coding sensitivity. Adjustments correspond to the two named questions individually for each model, not a multiplicity correction across these variants.'}
    if args.output:json_new(args.output,results)
    print(json.dumps(results,indent=2))
if __name__=='__main__':main()
