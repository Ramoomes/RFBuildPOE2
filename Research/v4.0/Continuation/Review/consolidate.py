"""Subset records from dual-engine independent reviewer; exclude incidental engine GUI startup diagnostics/paths."""
import json,sys
from pathlib import Path
def collect(logs,cls):
    def read(f):return [json.loads(l.split(' ',1)[1]) for l in f.read_text().splitlines() if l.startswith(cls+' ')]
    st=read(logs[0]);dv=read(logs[1]);assert st==dv and st
    return st
def main(root):
    out={'stable':'fe64d19f40608af7595d4a737441c7651aa33e2f','dev':'e18d730c3521b3845ae0e251cbc07a4b3c8db9c7',
         'independent_reviewer':True,'game_client_confirmed':False,'same_output_both_pins':True,'cases':[]}
    for sl in sorted(root.glob('stable.*.log')):
        kind=sl.name.split('.')[1]
        records=collect([sl,root/sl.name.replace('stable.','dev.',1)],'PLANNER_REVIEW' if 'planner' in kind else 'INDEPENDENT_REPLAY')
        if 'planner' in kind:
            out['planner_native_'+kind]=records;continue
        for r in records:
            r.pop('input_overrides',None)  # includes many irrelevant engine defaults
            r['enabled_persistent']={k:r['enabled_gems'].get(k,False) for k in ['Blasphemy','Despair','Time of Need','Withering Presence']}
            r.pop('enabled_gems');r['kind']=kind
            if kind=='bridge':
                # Initial bridge replay did not read generic BASE LifeRecoup; do not report it as a measurement.
                for row in r['rows']:row.pop('hit_recoup_pct',None)
            out['cases'].append(r)
    assert all(r['rows'][0]['native']>0 for r in out['cases']) and len(out['cases'])>=5
    return out
if __name__=='__main__':
    print(json.dumps(main(Path(sys.argv[1])),ensure_ascii=False,indent=2))
