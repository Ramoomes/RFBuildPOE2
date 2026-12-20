#!/usr/bin/env python3
"""One ZIP plus a byte-exact nested historical delivery; fail on archive or REC drift."""
import argparse,hashlib,io,json,os,re,zipfile
from pathlib import Path,PurePosixPath
H=lambda b:hashlib.sha256(b).hexdigest()
def safe(n):
    p=PurePosixPath(n)
    if not n or p.is_absolute() or '..' in p.parts or '\\' in n or n.endswith('/'):
        raise ValueError(n)
    return n
def crc_unique(z):
    a=[safe(n) for n in z.namelist()]
    assert len(set(a))==len(a) and z.testzip() is None
    return a
def verify(z,sha):
    a=crc_unique(z)
    lines=z.read('SHA256SUMS.txt').decode().splitlines()
    pairs=[x.split('  ',1) for x in lines]
    d={n:h for h,n in pairs}
    assert len(d)==len(pairs) and set(d)==set(a)-{'SHA256SUMS.txt'}
    assert all(H(z.read(n))==h for n,h in d.items())
    hp=next(x for x in a if re.fullmatch(r'History/Kitava_RF_v\d+\.\d+_full\.zip',x))
    b=z.read(hp);assert H(b)==sha
    with zipfile.ZipFile(io.BytesIO(b)) as old:
        oldfiles=crc_unique(old)
        rec=[n for n in oldfiles if n.startswith('Campaign-REC-v1.3/')]
        assert sum(n.endswith('.xml') for n in rec)==16
        assert all(z.read(n)==old.read(n) for n in rec)
        previous_pairs=[x.split('  ',1) for x in old.read('SHA256SUMS.txt').decode().splitlines()]
        assert {n for h,n in previous_pairs}==set(oldfiles)-{'SHA256SUMS.txt'}
        assert all(H(old.read(n))==h for h,n in previous_pairs)
    return {'members':len(a),'parent_members':len(oldfiles),'rec_xmls':16,'parent_sha256':sha}
def make(oldpath,stage,target,expect):
    assert oldpath.resolve()!=target.resolve()
    oldb=oldpath.read_bytes(); assert H(oldb)==expect
    files={safe(p.relative_to(stage).as_posix()):p.read_bytes() for p in stage.rglob('*') if p.is_file() and not p.is_symlink()}
    assert files and 'SHA256SUMS.txt' not in files
    name=safe('History/'+oldpath.name);assert name not in files
    files[name]=oldb
    with zipfile.ZipFile(io.BytesIO(oldb)) as old:
        oldfiles=crc_unique(old)
        for n in oldfiles:
            if n.startswith('Campaign-REC-v1.3/'):
                data=old.read(n)
                assert n not in files or files[n]==data
                files[n]=data
    files['SHA256SUMS.txt']=''.join(f'{H(b)}  {n}\n' for n,b in sorted(files.items())).encode()
    tmp=target.with_suffix('.checking')
    with zipfile.ZipFile(tmp,'w') as z:
        for n,b in sorted(files.items()):
            i=zipfile.ZipInfo(n,(2026,12,20,20,0,0));i.external_attr=0o644<<16
            i.compress_type=zipfile.ZIP_STORED if n.endswith(('.zip','.xz','.gz')) else zipfile.ZIP_DEFLATED
            z.writestr(i,b,compresslevel=9)
    with zipfile.ZipFile(tmp) as z: proof=verify(z,expect)
    os.replace(tmp,target)
    return {**proof,'file':target.name,'sha256':H(target.read_bytes()),'bytes':target.stat().st_size}
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for x in ('old','stage','target'):p.add_argument(x,type=Path)
    p.add_argument('parent_sha256')
    a=p.parse_args();print(json.dumps(make(a.old,a.stage,a.target,a.parent_sha256),ensure_ascii=False))
