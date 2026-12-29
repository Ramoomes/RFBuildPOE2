from pathlib import Path
import json,hashlib,base64,zlib,zipfile
base=Path('.')
name='Kitava_RF_3.0_Complete_Endgame.zip'
files=sorted(p for pattern in ['*.md','Kitava_RF_3.0.html','DATA/*','SCRIPTS/*','SOURCES/*','POB/*']for p in base.glob(pattern) if p.is_file())
assert len(list(Path('POB').glob('*.xml')))==86
for p in Path('POB').glob('*.xml'):
 assert zlib.decompress(base64.urlsafe_b64decode(p.with_suffix('.txt').read_bytes()))==p.read_bytes()
assert '@@JSON' not in Path('Kitava_RF_3.0.html').read_text()
manifest={'version':'3.0','date':'2026-12-29','engine':'PoB Community PoE2 0.28.0','status':'model, in-game check pending','files':{str(p):{'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in files}}
index=base/'MANIFEST.json'
index.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
with zipfile.ZipFile(name,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9)as z:
 for p in files+[index]:z.write(p)
with zipfile.ZipFile(name)as z:
 assert z.testzip() is None
 for n,a in manifest['files'].items():assert hashlib.sha256(z.read(n)).hexdigest()==a['sha256']
 print(len(z.namelist()),Path(name).stat().st_size,hashlib.sha256(Path(name).read_bytes()).hexdigest())
