#!/usr/bin/env python3
"""Emit structured, paired mechanic outputs and filtered source proofs."""
import argparse,csv,json
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('raw',type=Path);p.add_argument('out',type=Path)
a=p.parse_args();a.out.mkdir(exist_ok=True,parents=True)
def read(path,prefix):
    return [json.loads(l.split('\t',1)[1]) for l in path.read_text().splitlines() if l.startswith(prefix+'\t')]
def paired(name,prefix,key):
    x={tuple(r[k] for k in key):r for r in read(a.raw/(name+'_stable.log'),prefix)}
    y={tuple(r[k] for k in key):r for r in read(a.raw/(name+'_engine.log'),prefix)}
    for row in (*x.values(),*y.values()):row.pop('saveBytes',None)
    assert x and x==y,(name,len(x),len(y),[k for k in x if k not in y or x[k]!=y[k]][:3])
    return x
def save(name,fields,rows):
    with (a.out/name).open('w',newline='') as f:
        w=csv.writer(f);w.writerow(fields);w.writerows(rows)
x=paired('support_registry','SUPPORT',['pobId'])
with (a.out/'Registry_Mechanics.ndjson').open('w') as f:
    for v in x.values():f.write(json.dumps(v,ensure_ascii=False,sort_keys=True)+'\n')
fields=['name','variant','tier','pobId','gameId','color','cannotSupportItemSkill']
save('Registry_Index.csv',[*fields,'attribute_profile','Radiance_tag_compatible','Time_Of_Need_tag_compatible','Ember_Fusillade_tag_compatible','Flameblast_tag_compatible','Firestorm_tag_compatible','rule','stat_ids'],(
    [*(r.get(k,'') for k in fields),'/'.join(map(str,r['attributeProfile'])),
     *(r['geo'].get(id,'') for id in ('RadiancePlayer','TimeOfNeedPlayer','EmberFusilladePlayer','FlameblastPlayer','FirestormPlayer')),
     r['description'],';'.join(sorted({s for st in r['stats'] for s in st['statKeys'] if s}))] for r in x.values()))
z=paired('support_AB','REOPEN24',['id'])
base=z['Support29_Base',]
wel=['id','active','light','duration','radius','nativeFlammabilityProxy','nativeToolTip','spirit','regen']
out=[]
cases=json.loads((a.raw/'support_cases/support_cases.json').read_text())
for v in cases:
    q=z[v['id'],];assert set(q['applied'])==set(v['applied_requests']),(q['id'],q['applied'],v['applied_requests'])
    full=q['light']*q['duration']; f0=base['light']*base['duration']
    out.append([*(q[k] for k in wel),q['pools']['drained']['Physical'],';'.join(q['applied']),full,
        q['light']-base['light'],(q['light']/base['light']-1)*100,full-f0,(full/f0-1)*100,
        q['light']*min(3,q['duration']),q['light']*min(3,q['duration'])-base['light']*min(3,base['duration'])])
save('Native_Support_AB.csv',[*wel,'depleted_phys','applied','one_full_ignite','delta_active','pct_active','delta_full','pct_full','damage_3s_from_apply','delta_damage_3s_from_apply'],out)
try:
    y=paired('source','SOURCE29',['profile','target','effect'])
except (AssertionError,FileNotFoundError):
    print('Source batch not ready');y={}
if y:
    fs=['profile','target','effect','level','skillLevel','active','duration','firePreMitAverage','nativeChanceOnHit','nativeDPS','radius','lightUncorrected','enemyThreshold']
    save('Native_Damage_Sources_AB.csv',[*fs,'delta_active_pct','delta_fire_pre_hit_pct','delta_native_proxy_pp'],(
        [*(v.get(f,'') for f in fs),(v['active']/y[(v['profile'],v['target'],'baseline')]['active']-1)*100,
          ((v['firePreMitAverage']/y[(v['profile'],v['target'],'baseline')]['firePreMitAverage']-1)*100 if y[(v['profile'],v['target'],'baseline')]['firePreMitAverage'] else ''),
          v['nativeChanceOnHit']-y[(v['profile'],v['target'],'baseline')]['nativeChanceOnHit']] for v in y.values()))
print('Verified cross-engine:',len(x),'support variants;',len(z),'native support fixtures;',len(y),'source/target A/B rows.')
