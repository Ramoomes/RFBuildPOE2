#!/usr/bin/env python3
"""Build codes from exactly the released plain XML bytes, then verify round-trip."""
from pathlib import Path
from base64 import urlsafe_b64encode, urlsafe_b64decode
import sys,zlib
for p in map(Path,sys.argv[1:]):
 raw=p.read_bytes()
 code=urlsafe_b64encode(zlib.compress(raw,9)).rstrip(b'=')
 assert zlib.decompress(urlsafe_b64decode(code+b'='*(-len(code)%4)))==raw
 p.with_suffix('.pob.txt').write_bytes(code+b'\n')
