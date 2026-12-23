#!/usr/bin/env python3
"""Build a single private checkpoint ZIP; no external dependencies or in-place writes."""
import argparse
import base64
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import re
import xml.etree.ElementTree as ET
import zipfile
import zlib

BASE_SHA = '7089572fab7982d8415827371d9c13b10d7a0ebc1633fd08e8d12e41a0c8e98f'
BASE_NAME = 'Kitava_RF_v3.2_MasterPlan_checkpoint.zip'

def digest(data): return hashlib.sha256(data).hexdigest()

def safe(name):
    elems = PurePosixPath(name).parts
    return (str(PurePosixPath(name)) == name and all(
        e not in ('', '.', '..', '/') and not e.endswith(('.', ' ')) and
        not re.search(r'[<>:"\\|?*\x00-\x1F]', e) and
        not re.fullmatch(r'(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\..*)?', e, re.I)
        for e in elems))

def members(z):
    names = [f.filename for f in z.infolist() if not f.is_dir()]
    if not all(map(safe, names)) or len({n.casefold() for n in names}) != len(names):
        raise ValueError("Unsafe path, duplicate or case collision")
    if z.testzip() is not None:
        raise ValueError("CRC check failed")
    return set(names)

def artifact_triples(files, prefix):
    data = [p for p in files if p.startswith(prefix)]
    seen = {}
    for x in data:
        if x.endswith('.pob.txt'):
            kind, stem = 'code', x.rsplit('/',1)[-1][:-8]
        elif x.endswith('.xml'):
            kind, stem = 'xml', x.rsplit('/',1)[-1][:-4]
        elif x.endswith('.build'):
            kind, stem = 'planner', x.rsplit('/',1)[-1][:-6]
        else:
            continue
        d = seen.setdefault(stem,{})
        if kind in d: raise ValueError('Duplicate profile ' + stem)
        d[kind] = x
    for stem, d in seen.items():
        if set(d) != {'code','xml','planner'}: raise ValueError('Incomplete profile ' + stem)
        blob = files[d['xml']]
        root = ET.fromstring(blob)
        en = files[d['code']].strip()
        imported = zlib.decompress(base64.urlsafe_b64decode(en + b'=' * (-len(en) % 4)))
        if imported != blob or root.tag not in ('PathOfBuilding','PathOfBuilding2'): raise ValueError('Wrong PoB import ' + stem)
        planner = json.loads(files[d['planner']])
        if not all(planner.get(k) for k in ('name','description','passives','skills')):
            raise ValueError('Empty Planner fields ' + stem)
    return len(seen)

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('baseline', type=Path)
    ap.add_argument('release_tree', type=Path, help='Staged v3.3-specific additions, including START_RU.md')
    ap.add_argument('output', type=Path)
    a = ap.parse_args()
    old = a.baseline.read_bytes()
    if digest(old) != BASE_SHA: raise ValueError('Wrong previous release')
    with zipfile.ZipFile(io.BytesIO(old)) as z:
        names = members(z)
        practical = {n:z.read(n) for n in names if n.startswith(('Planner_Install/', 'Adaptive_Progression/'))}
        existing = {n:z.read(n) for n in ('Install-Planner.ps1','install_planner.py')}
    base_planners = [n for n in practical if n.startswith('Planner_Install/') and n.endswith('.build')]
    if len(base_planners)!=45: raise ValueError('Wrong base planner selection')
    for n in base_planners:
        leaf=n.split('/')[-1].replace('Kitava-MP1','Kitava-Adaptive',1)
        mirrors=[v for k,v in practical.items() if k.startswith('Adaptive_Progression/') and k.split('/')[-1]==leaf]
        if len(mirrors)!=1: raise ValueError('Planner mirror missing '+leaf)
        lhs, rhs = json.loads(mirrors[0]), json.loads(practical[n])
        lhs.pop('name',None); rhs.pop('name',None)
        if lhs!=rhs: raise ValueError('Planner mirror mismatch '+leaf)
    files = {**practical, **existing, 'History/'+BASE_NAME:old}
    for f in a.release_tree.rglob('*'):
        if f.is_symlink(): raise ValueError('Symlink')
        if not f.is_file(): continue
        rel=f.relative_to(a.release_tree).as_posix()
        if not safe(rel) or rel in files or rel.startswith(('.git/','History/')):
            raise ValueError('Collision or unsafe addition '+rel)
        files[rel]=f.read_bytes()
    if 'START_RU.md' not in files: raise ValueError('Missing handoff')
    n_profiles = artifact_triples(files,'Research/v3.3/Builds/')
    if n_profiles < 2: raise ValueError('Expected two or more v3.3 research triples')
    files['MANIFEST_SHA256.txt']=''.join(f'{digest(files[n])}  {n}\n' for n in sorted(files)).encode()
    if len({n.casefold() for n in files}) != len(files): raise ValueError('Case collision')
    with zipfile.ZipFile(a.output,'x') as z:
        for n,b in sorted(files.items()):
            stored=n.endswith('.zip')
            info=zipfile.ZipInfo(n,(2026,12,21,0,0,0))
            info.compress_type=zipfile.ZIP_STORED if stored else zipfile.ZIP_DEFLATED
            z.writestr(info,b,compresslevel=None if stored else 9)
    with zipfile.ZipFile(a.output) as z:
        if set(files)!=members(z) or any(z.read(n)!=b for n,b in files.items()):
            raise ValueError('Readback mismatch')
    print(json.dumps({'archive':a.output.name,'files':len(files),'adaptive_install':45,
        'v33_triples':n_profiles,'byte_exact_v32':BASE_SHA,
        'bytes':a.output.stat().st_size,'sha256':digest(a.output.read_bytes())}, ensure_ascii=False))
if __name__ == '__main__': main()
