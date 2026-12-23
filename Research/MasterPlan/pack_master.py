"""Deterministic, offline creation of the single owner-facing ZIP from a verified staging directory."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import stat
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('stage', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    root, out = args.stage.resolve(), args.output.resolve()
    if out.is_relative_to(root):
        parser.error('output must be outside of the input directory')
    if out.exists():
        parser.error('output already exists; use a new path')
    files={}
    for p in root.rglob('*'):
        rel=p.relative_to(root).as_posix()
        if p.is_symlink():
            raise ValueError(f'symlinks are not permitted: {rel}')
        if p.is_file():
            if any(q in {'.git','.env','__pycache__','.cache'} for q in p.relative_to(root).parts):
                raise ValueError(f'temporary or secret path: {rel}')
            if rel!='SHA256SUMS.txt':
                files[rel]=p.read_bytes()
    index=''.join(f'{sha256(data).hexdigest()}  {rel}\n' for rel,data in sorted(files.items())).encode()
    files['SHA256SUMS.txt']=index
    with ZipFile(out,'x',compression=ZIP_DEFLATED,compresslevel=7) as z:
        for rel, data in sorted(files.items()):
            info=ZipInfo(rel,date_time=(2026,12,21,0,0,0))
            info.create_system=3
            info.external_attr=(stat.S_IFREG | 0o644)<<16
            z.writestr(info,data,compress_type=ZIP_DEFLATED,compresslevel=7)
    with ZipFile(out) as z:
        assert z.testzip() is None
        assert all(z.read(n)==b for n,b in files.items())
    print(f'{len(files)} entries; SHA-256 {sha256(out.read_bytes()).hexdigest()}')
if __name__=='__main__': main()
