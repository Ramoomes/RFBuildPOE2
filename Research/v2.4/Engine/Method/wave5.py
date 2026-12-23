from pathlib import Path
import xml.etree.ElementTree as E,itertools,json,re,sys,hashlib
P=Path(sys.argv[1]);m=[];seen=set()
def make(src,g,esn,hl):
 x=E.parse(P/(src+'.xml')).getroot();it=lambda k:x.find(f"Items/Item[@id='{k}']")
 b=it(16);a=['Burning Nature','Burnout','Lasting Trauma']
 for i,name in enumerate(g):b.text=b.text.replace('Allocates '+a[i]+'\n','Allocates '+name+'\n')
 if hl:
  b=it(4);b.text=re.sub(r'(?m)^\{enchant\}Allocates .+$','{enchant}Allocates '+hl,b.text)
 for k in [30,31,23,24,22,20,19][:esn]:
  b=it(k)
  if b is None or 'Rarity: RARE' not in b.text or 'Sapphire' not in b.text:continue
  # Same side: replace offensive prefix by 18% maximum ES in actual Sapphire affix pool. Never duplicate or add a fifth mod.
  if '18% increased maximum Energy Shield' not in b.text:
   b.text=b.text.replace('12% increased Ignite Magnitude','18% increased maximum Energy Shield').replace('12% increased Elemental Damage','18% increased maximum Energy Shield')
 raw=E.tostring(x);h=hashlib.sha256(raw).hexdigest()
 if h in seen:return
 seen.add(h);id='F'+f'{len(m):03d}';(P/(id+'.xml')).write_bytes(raw);m.append(dict(id=id,sha256=h,src=src,megalomaniac=g,es_sapphires=esn,head_anoint=hl))
for src in ['A044','A055','D018','A033']:
 for g in [('Patient Barrier',),('Mental Perseverance',),('Spiral into Depression',),('Patient Barrier','Melding'),('Spiral into Depression','Patient Barrier'),('Mental Perseverance','Patient Barrier','Melding'),('Patient Barrier','Melding','Spiral into Depression')]:
  for n in [0,4]:make(src,g,n,None)
for src in ['C042','C054']:
 for g in [('Spiral into Depression',),('Patient Barrier',),('Mental Perseverance','Patient Barrier')]:make(src,g,0,None)
(P.parent/'Method/wave5.json').write_text(json.dumps(m,indent=1));print(len(m))
