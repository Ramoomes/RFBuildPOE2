"""Same-context numeric frontier. Price/LIVE/whole-item proof remain hard gates."""
import argparse,csv
from math import isfinite

OBJ=("model_applied","model_one_ignite","radius","speed_pct","dryPhys","dryFire","dryCold","dryLightning","dryChaos","ehp","regen")
def num(r,k): return float(r[k])
def dominates(a,b):
    pairs=[(num(a,k),num(b,k)) for k in OBJ]
    return all(x>=y-1e-7 for x,y in pairs) and any(x>y+1e-7 for x,y in pairs)
def gate(r):
    return (num(r,'dryPhys')>=12000 and num(r,'ehp')>=55000 and num(r,'regen')>=300 and
            num(r,'radius')>=3.7 and r['resists']=='90/90/90/75' and r.get("structural_numeric_gate")=="True")
def run(src,out):
    with open(src,newline='') as f: candidates=list(csv.DictReader(f))
    protected=[r for r in candidates if gate(r)]
    assert len(protected)<=len(candidates) and all(all(isfinite(num(r,k)) for k in OBJ) for r in protected)
    fnt=[r for r in protected if not any(dominates(j,r) for j in protected if j is not r)]
    cols=['id',*OBJ,'resists','market','game','practical_rank']
    with open(out,'w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=cols,extrasaction='ignore');w.writeheader()
        w.writerows({**r,'practical_rank':'HOLD_NOT_FULLY_EVIDENCED'} for r in sorted(fnt,key=lambda r:-num(r,'model_applied')))
    print(len(candidates),len(protected),len(fnt),max(num(r,'model_applied') for r in fnt))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('inputs');p.add_argument('output');a=p.parse_args()
    g={k:'1' for k in OBJ}; h=dict(g,model_applied='2'); assert dominates(h,g) and not dominates(g,h) and not dominates(g,g)
    run(a.inputs,a.output)
