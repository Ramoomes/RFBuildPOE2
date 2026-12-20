#!/usr/bin/env python3
"""Native equality is a structural gate, not item legality nor live gameplay."""
import argparse,csv,json
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
for n in ('manifest','stable','dev','out'):p.add_argument(n,type=Path)
a=p.parse_args()
def read(f):
    out={}
    for l in f.read_text().splitlines():
        if l.startswith('REOPEN24\t'):
            q=json.loads(l.split('\t',1)[1]);assert q['id'] not in out
            out[q['id']]=q
    return out
man={x['id']:x for x in json.loads(a.manifest.read_text())}
s,d=read(a.stable),read(a.dev)
assert set(s)==set(d)==set(man),(set(man)-set(s),set(man)-set(d))
axes=('base','active','nativeToolTip','light','duration','radius','move','regen','resists','spirit','ehp','pools','points','asc','required','attributes','applied','characterLevel')
rows=[]
for id,r in s.items():
    q=d[id]
    assert all(r[key]==q[key] for key in axes),(id,[key for key in axes if r[key]!=q[key]])
    lv=r['characterLevel']; assert r['base']=='RadiancePlayer' and 0<=r['spirit'] and 0<=r['asc']<=8 and r['points']<=123
    assert all(x>=y for x,y in zip(r['attributes'],r['required'])),(id,r['attributes'],r['required'])
    assert not r['illegal'],(id,r['illegal'])
    dr=r['pools']['drained'];ref=r['pools']['reference']
    rows.append(dict(id=id,status=man[id]['status'],level=lv,asc_paid=r['asc'],normal_points=r['points'],native_active=r['active'],
        native_tooltip=r['nativeToolTip'],light_model_active=r['light'],seconds=r['duration'],one_light=r['duration']*r['light'],
        from_apply_0_5=r['light']*min(.5,r['duration']),from_apply_1=r['light']*min(1.,r['duration']),
        from_apply_2=r['light']*min(2.,r['duration']),from_apply_3=r['light']*min(3.,r['duration']),
        from_apply_5=r['light']*min(5.,r['duration']),m=r['radius'],native_radius=r['nativeRadius'],move=r['move'],ehp=r['ehp'],
        depleted_phys=dr['Physical'],ward0_phys=ref['Physical'],depleted_fire=dr['Fire'],depleted_cold=dr['Cold'],
        depleted_lightning=dr['Lightning'],depleted_chaos=dr['Chaos'],regen=r['regen'],free_spirit=r['spirit'],
        res='/'.join(map(str,r['resists'])),maxres='/'.join(map(str,r['maxResists'])),attr='/'.join(map(str,r['attributes'])),
        attr_floor='/'.join(map(str,r['required'])),supports=';'.join(r['applied']),origin=man[id]['source_basename'],origin_sha256=man[id]['source_sha256']))
with a.out.open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
print('Selected native proofs exact, both engines:',len(rows))
