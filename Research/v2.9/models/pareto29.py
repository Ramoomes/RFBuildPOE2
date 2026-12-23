#!/usr/bin/env python3
"""Pareto and paired scenario trade-off table. Never imputes missing costs or live cadence."""
import argparse,csv,math,statistics
from collections import defaultdict
from pathlib import Path
def load(p):
    with open(p,encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def save(p,rows):
    if not rows:raise ValueError(f'no rows: {p}')
    with open(p,'w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def dominates(a,b,keys):
    pos=neg=False
    for key in keys:
        d=float(a[key])-float(b[key])
        delta=1e-10*max(1,abs(float(a[key])),abs(float(b[key])))
        if d>delta:pos=True
        if d<-delta:neg=True
    return pos and not neg
def compare(a,b):
    if a=='' or b=='':return '',''
    a,b=float(a),float(b);return b-a,(b/a-1)*100 if a else ''
def run(profile_path,scenario_path,out,control):
    p=Path(out);p.mkdir(exist_ok=True,parents=True)
    profiles={r['id']:r for r in load(profile_path)}
    ref=profiles[control]
    rows=load(scenario_path)
    group=defaultdict(dict)
    idx=('pack','hp_hypothesis','period_hypothesis_s','base_chip_hypothesis')
    for r in rows:
        key=tuple(r[k] for k in idx)
        assert r['id'] not in group[key]
        group[key][r['id']]=r
    met=('p_ignite_any','p_one_pass_eventual_kill','p_kill_before_exit','expected_damage_by_3s_from_entry')
    weights=defaultdict(list);dl=[]
    for key,rr in sorted(group.items()):
        b=rr[control]
        for i,a in rr.items():
            if set(rr)!=set(profiles):raise ValueError('missing paired scenario')
            record={'id':i,'control':control,**dict(zip(idx,key))}
            for k in (*met,'mean_ignite_delay_s_given_success'):
                v,d=compare(b[k],a[k])
                record.update({k+'_base':b[k],k+'_trial':a[k],k+'_abs':v,k+'_pct':d})
            dl.append(record)
            # No field is a measured expectation of the actual game; this is unweighted across explicit grid.
            route_ref=float(ref['speed']);route_alt=float(profiles[i]['speed'])
            weights[i].append((float(a[met[0]]),float(a[met[1]]),float(a[met[2]]),float(a[met[3]]),
                float(a[met[1]])*route_alt/route_ref, float(a[met[1]])-float(b[met[1]])))
    save(p/'Paired_Scenarios.csv',dl)
    summary=[]
    for i,ls in weights.items():
        c=profiles[i]
        ev=tuple(statistics.mean(v) for v in zip(*ls))
        pref=sum(v[-1]>1e-9 for v in ls);suff=sum(v[-1]<-1e-9 for v in ls)
        summary.append({**c,'one_application':float(c['dps'])*float(c['duration']),
            'mean_ignite_grid':ev[0],'mean_eventual_kill_grid':ev[1],'mean_kill_before_exit_grid':ev[2],
            'mean_early3_grid':ev[3],'mean_pass_efficiency_grid':ev[4],'mean_diff_kill_pp':100*ev[5],
            'scenarios':len(ls),'wins_paired':pref,'loses_paired':suff,'ties_paired':len(ls)-pref-suff})
    dims=('dps','one_application','depleted','regen','radius','speed','mean_early3_grid','mean_eventual_kill_grid')
    for a in summary:
        eligible=[b for b in summary if a['track']==b['track'] and b['id']!=a['id']]
        a['pareto_membership']='yes' if not any(dominates(b,a,dims) for b in eligible) else 'no'
        a['dominators']=';'.join(b['id'] for b in eligible if dominates(b,a,dims))
    save(p/'Pareto_and_Sensitivity.csv',sorted(summary,key=lambda a:(a['track'],-a['mean_pass_efficiency_grid'],a['id'])))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('profiles','scenarios','out','control'):p.add_argument(name)
    o=p.parse_args();run(o.profiles,o.scenarios,o.out,o.control)
