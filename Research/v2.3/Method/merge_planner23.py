#!/usr/bin/env python3
"""Copy old .build entry bytes as-is, then append fresh native exports."""
from pathlib import Path
import sys, json, zipfile, hashlib
old, dir, dest=map(Path,sys.argv[1:4])
with zipfile.ZipFile(old) as src, zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as out:
 for n in src.namelist():
  out.writestr('README_v2.2.txt' if n=='README.txt' else n,src.read(n))
 for p in sorted(dir.rglob('*.build')):
  x=p.read_bytes(); j=json.loads(x)
  assert j.get('name') and j.get('passives') and j.get('skills') and j.get('inventory_slots'),p
  out.writestr(str(p.relative_to(dir)) if p.parent!=dir else 'Endgame-v2.3/'+p.name,x)
 out.writestr('README.txt',"Kitava RF v2.3. Endgame-v2.3 adds native PoB BuildExportPoE2 exports. Earlier .build bytes preserved. Use individual .build files, not this ZIP.\nWindows: %USERPROFILE%\\Documents\\My Games\\Path of Exile 2\\BuildPlanner\nhttps://www.pathofexile.com/developer/docs/game#buildplanner\nClient import not verified. Radiance is granted by Radiant Grief; equip manually if the Planner omits it.\n")
with zipfile.ZipFile(old) as src, zipfile.ZipFile(dest) as out:
 assert out.testzip() is None
 a=[n for n in src.namelist() if n.endswith('.build')]
 b=[n for n in out.namelist() if n.endswith('.build')]
 assert len(a)==161 and len(b)==161+len(list(dir.rglob('*.build')))
 assert all(src.read(n)==out.read(n) for n in a)
 print('preserved/new total',len(a),len(b),'sha256',hashlib.sha256(dest.read_bytes()).hexdigest())
