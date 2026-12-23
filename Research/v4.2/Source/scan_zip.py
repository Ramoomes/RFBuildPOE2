"""Recursive, read-only publication screening. Reports names and pattern IDs only,
never prints suspected secret values. Import codes and base64 data alone are not
secrets. This is a bounded scanner, not a proof of absence of all secrets."""
import re,sys,zipfile,io,json,hashlib
from pathlib import Path,PurePosixPath
rules={'private_key':rb'-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----','github_token':rb'\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})\b','aws_key':rb'\b(?:AKIA|ASIA)[A-Z0-9]{16}\b','access_secret':rb'(?i)(?:api[_-]?key|access[_-]?token|client[_-]?secret|password|authorization|POESESSID|session[_-]?token)["\']?\s*[:=]\s*["\'][A-Za-z0-9_\-.+/=]{20,}["\']','bearer':rb'(?i)Bearer\s+[A-Za-z0-9_.\-/+=]{24,}','telegram_token':rb'\b\d{8,12}:[A-Za-z0-9_-]{30,}\b','email':rb'(?i)\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b'}
rows=[];count=0;total=0
def scan(a,p,depth):
 global count,total
 if depth>8:raise RuntimeError('nested depth limit')
 with zipfile.ZipFile(a) as z:
  assert z.testzip() is None
  for info in z.infolist():
   name=info.filename;pp=PurePosixPath(name);assert not pp.is_absolute() and '..' not in pp.parts
   if info.is_dir():continue
   if info.file_size>200*1024**2 or total>1_500_000_000:raise RuntimeError('scan bounds')
   raw=z.read(info);count+=1;total+=len(raw);full=p+'/'+name
   if raw[:4]==b'PK\x03\x04' and zipfile.is_zipfile(io.BytesIO(raw)):scan(io.BytesIO(raw),full,depth+1);continue
   if any(t in name.lower() for t in ['.env','credentials','id_rsa','token.json','session.json','.pem']):rows.append([full,'risk_filename'])
   if b'\x00' in raw[:2048]:continue
   for rid,rx in rules.items():
    if re.search(rx,raw):rows.append([full,rid])
f=Path(sys.argv[1]);scan(f,f.name,0);print(json.dumps(dict(archive=f.name,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),files=count,expanded_bytes=total,flags=rows),indent=2,ensure_ascii=False))
