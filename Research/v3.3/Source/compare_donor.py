"""Confirm versioned donor examples in both pinned native engines, not in-game."""
from pathlib import Path
import argparse, json, hashlib, math

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('donors',type=Path,help='Archived Public_Exact_Item_Observations.json')
p.add_argument('proof_dir',type=Path)
p.add_argument('inputs_dir',type=Path)
a=p.parse_args()
ledger={o['id']:o for o in json.loads(a.donors.read_text())['exact_donor_checks']}
def read_logs(p):
    with p.open() as f:
        rows=[json.loads(l.split('\t',1)[1]) for l in f if l.startswith('REOPEN24\t')]
    assert len(rows)==2
    return {r['id']:r for r in rows}
s,d=[read_logs(a.proof_dir/f'donor_{e}.log') for e in ['stable','dev']]
assert set(s)==set(d)
out=[]
for k,x in sorted(s.items()):
    sha=hashlib.sha256((a.inputs_dir/f'{k}.xml').read_bytes()).hexdigest()
    assert ledger[k]['sha256']==sha
    y=d[k]
    for field in ['active','light','radius','duration','regen','ehp']:
        assert math.isclose(x[field],y[field],abs_tol=1e-7,rel_tol=1e-9),(k,field,x[field],y[field])
    for field in ['pools','resists','illegal','attributes','required','jewelNodesActive','base','points','asc','applied','spirit']:
        assert x[field]==y[field],(k,field,x[field],y[field])
    assert x['illegal']==[] and x['spirit']>=0 and all(x['jewelNodesActive'].values()) and all(a>=b for a,b in zip(x['attributes'],x['required']))
    out.append(dict(id=k,source_xml_sha256=sha, scope="historical whole donor mosaic, full-lot price and live unknown",matched_pins=True,configured_neutral=True,
        native=x['active'],model=x['light'],full_ignite=x['light']*x['duration'],duration=x['duration'],max_drained=x['pools']['drained'],
        radius_m=x['radius'],ehp=x['ehp'],regen=x['regen'],resists=x['resists'],attributes=x['attributes'],required=x['required'],spirit=x['spirit']))
print(json.dumps(out,ensure_ascii=False,indent=2))
