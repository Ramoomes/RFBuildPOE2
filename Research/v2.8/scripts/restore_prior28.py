#!/usr/bin/env python3
"""Restore all *member bytes* of parent v2.7 from v2.8, preserving its filenames."""
import argparse, hashlib, io, json, tarfile, zipfile
from pathlib import Path, PurePosixPath
p=argparse.ArgumentParser(description=__doc__);p.add_argument('package',type=Path);p.add_argument('target',type=Path);a=p.parse_args()
assert a.package.resolve()!=a.target.resolve() and not a.target.exists()
H=lambda s:hashlib.sha256(s).hexdigest()
with zipfile.ZipFile(a.package) as z:
    assert z.testzip() is None
    data=json.loads(z.read('History/v2.7_preservation.json'))
    with tarfile.open(fileobj=io.BytesIO(z.read(data['archive'])),mode='r:xz') as t:
        members={m.name:t.extractfile(m).read() for m in t if m.isfile()}
    with zipfile.ZipFile(a.target,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as out:
        for n,meta in sorted(data['files'].items()):
            s=PurePosixPath(n);assert not s.is_absolute() and '..' not in s.parts and '\\' not in n
            b=z.read(meta['direct']) if 'direct' in meta else members[meta['member']]
            assert H(b)==meta['sha256'],n
            out.writestr(n,b)
with zipfile.ZipFile(a.target) as o:
    assert o.testzip() is None and len(o.namelist())==len(data['files'])
print(f'OK: {len(data["files"])} exact verified historical member bytes; outer ZIP metadata can differ.')
