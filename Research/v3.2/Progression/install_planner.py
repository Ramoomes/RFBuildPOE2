"""Copy only new, verified Kitava .build files. Default = preview. Python 3.8+."""
import argparse, csv, hashlib, json, os, re, secrets, shutil, stat, sys, tempfile
from pathlib import Path
from datetime import datetime, timezone

def sha(b): return hashlib.sha256(b).hexdigest()

def file_sha(path):
    digest=hashlib.sha256()
    with path.open('rb') as reader:
        for block in iter(lambda: reader.read(1048576), b''): digest.update(block)
    return digest.hexdigest()

def no_links(path):
    path = Path(path).absolute()
    for p in (path,) + tuple(path.parents):
        if not os.path.lexists(p): continue
        st = p.lstat()
        if stat.S_ISLNK(st.st_mode) or getattr(st, 'st_file_attributes', 0) & 0x400:
            raise ValueError('Refusing linked/reparse path: ' + str(p))
    return path

def inventory(d):
    seen={}
    if d.exists():
        for p in d.iterdir():
            if p.suffix.lower() != '.build': continue
            no_links(p)
            if not p.is_file(): raise ValueError('Not a normal file: '+str(p))
            k=p.name.casefold()
            if k in seen: raise ValueError('Case collision in destination: '+p.name)
            seen[k]=p
    return seen

def apply_bundle(src, dest, only, apply=False):
    src=no_links(src); dest=no_links(dest)
    if dest.name.casefold()!='buildplanner' or dest.parent.name.casefold()!='path of exile 2' or not dest.parent.is_dir():
        raise ValueError('Choose an existing Path of Exile 2 preferences directory and its BuildPlanner child.')
    if src==dest or dest in src.parents or src in dest.parents: raise ValueError('Source/destination overlap')
    m=no_links(src/'MANIFEST.csv'); selected={v.casefold() for v in only}
    with m.open(encoding='utf-8',newline='') as f: rows=list(csv.DictReader(f))
    if not rows: raise ValueError('Empty manifest')
    expected={}; data={}
    for row in rows:
        name=row['filename']; k=name.casefold()
        if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]*\.build',name) or k in expected: raise ValueError('Unsafe or duplicate filename: '+name)
        if re.fullmatch(r'(?:con|prn|aux|nul|com[1-9]|lpt[1-9])',name.split('.')[0],flags=re.I): raise ValueError('Reserved Windows filename')
        p=no_links(src/name); blob=p.read_bytes()
        if not re.fullmatch(r'[0-9a-f]{64}',row['sha256']) or sha(blob)!=row['sha256']: raise ValueError('Hash mismatch: '+name)
        b=json.loads(blob)
        if not isinstance(b,dict) or not isinstance(b.get('name'),str) or not b['name'].strip(): raise ValueError('Invalid build: '+name)
        expected[k]=name; data[k]=blob
    if selected-expected.keys(): raise ValueError('Unknown --only name: '+', '.join(sorted(selected-expected.keys())))
    if set(inventory(src))!=set(expected): raise ValueError('Flat source / manifest mismatch')
    existing=inventory(dest); rows_out=[]
    for k in sorted(selected or expected.keys()):
        old=existing.get(k)
        status='NEW' if old is None else ('IDENTICAL' if file_sha(old)==sha(data[k]) else 'CONFLICT-SKIP')
        rows_out.append((k,status))
        print(status,expected[k])
    if not apply or not any(s=='NEW' for _,s in rows_out): return rows_out,None
    # Back up every existing .build outside the watched directory, before any copy.
    size=sum(p.stat().st_size for p in existing.values())+sum(len(data[k]) for k,s in rows_out if s=='NEW')
    system_volume=os.name=='nt' and os.path.splitdrive(str(dest))[0].casefold()==os.getenv('SystemDrive','C:').casefold()
    reserve=5*1024**3 if system_volume else 16*1024**2
    if shutil.disk_usage(dest.parent).free < size+reserve: raise IOError('Not enough free space for backup and new files')
    stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+secrets.token_hex(4)
    backup=dest.parent/('KitavaPlannerBackup-'+stamp)
    backup.mkdir(); backed=[]
    for p in existing.values():
        with p.open('rb') as src_file,(backup/p.name).open('xb') as target:
            shutil.copyfileobj(src_file,target,1048576)
        original=file_sha(p)
        if file_sha(backup/p.name)!=original: raise IOError('Backup verification failed: '+p.name)
        backed.append((p.name,original))
    receipt=backup/'RECEIPT.jsonl'
    with receipt.open('x',encoding='utf-8') as log:
        log.write(json.dumps({'backup':backed,'destination':str(dest)},ensure_ascii=False)+'\n'); log.flush()
        dest.mkdir(exist_ok=True)
        for k,action in rows_out:
            if action!='NEW': continue
            final=dest/expected[k]
            if k in inventory(dest): print('CONCURRENT-SKIP',expected[k]); continue
            # Publish only after the complete, hashed file exists. Never replace a destination.
            with tempfile.NamedTemporaryFile(dir=dest,suffix='.kitava-tmp',delete=False) as f:
                tmp=Path(f.name); f.write(data[k]); f.flush(); os.fsync(f.fileno())
            try:
                if sha(tmp.read_bytes())!=sha(data[k]): raise IOError('Staging hash mismatch')
                try:
                    if os.name=='nt': os.rename(tmp, final) # Windows rename without replacement
                    else: os.link(tmp, final)              # fails if path already exists
                except FileExistsError:
                    print('CONCURRENT-SKIP',expected[k]); continue
                if sha(final.read_bytes())!=sha(data[k]): raise IOError('Destination hash mismatch')
                log.write(json.dumps({'added':final.name,'sha256':sha(data[k])})+'\n'); log.flush()
            finally:
                if tmp.exists(): tmp.unlink() # only the unique temporary file created above
    print('BACKUP:',backup); return rows_out,backup

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',type=Path,default=Path(__file__).resolve().parent/'Planner_Install')
    p.add_argument('--dest',type=Path,required=True, help='full game preferences Path of Exile 2/BuildPlanner folder')
    p.add_argument('--only',action='append',default=[],metavar='FILE.build')
    p.add_argument('--apply',action='store_true',help='otherwise print preview and do not write')
    a=p.parse_args(argv)
    try: apply_bundle(a.source,a.dest,a.only,a.apply)
    except (KeyError,ValueError,OSError) as e:
        print('STOP:',e,file=sys.stderr); return 1
    return 0

if __name__=='__main__': raise SystemExit(main())
