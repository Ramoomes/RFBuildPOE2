from pathlib import Path
import sys,itertools,xml.etree.ElementTree as E,re,hashlib,json
base=Path(sys.argv[1]); dst=Path(sys.argv[2]); manifest=[];seen=set()
def it(x,k):return x.find(f"Items/Item[@id='{k}']")
def realadd(x,id,k,v,fromcorrupted=False):
 a=it(x,id);t=a.text;i=re.search(r'Implicits: (\d+)',t);assert i
 t=t[:i.start()]+f'Implicits: {int(i.group(1))+1}\n'+'{corrupted}'+k+t[i.end():]
 if fromcorrupted: t=t.replace('\nCorrupted\n','\nTwice Corrupted\n')
 else:
  assert 'Twice Corrupted' not in t and not re.search(r'\nCorrupted\s*$',t); t=t.strip()+'\nCorrupted\n'
 a.text=t
def alter(src,flower,pal,arm,spec,anoint,merge):
 x=E.parse(base/(src+'.xml')).getroot()
 if flower:realadd(x,6,'{tags:gem}+1 to Level of all Skills',None,True)
 if arm:realadd(x,1,'{tags:fire_resistance,cold_resistance,lightning_resistance,fire,cold,lightning,elemental,elemental_resistance,resistance}+1% to all Maximum Elemental Resistances',None)
 if pal:
  it(x,18).text=it(x,18).text.replace('Moderate Scorching Affinity','Moderate Vitae Affinity')
 if spec:
  # Replace real socketed passives, not Tabula which forbids uniques. Never more than 3 Grand Spectrums.
  # Native parser resolves the Ruby variant by its base.
  for n in [22,23,24][:spec]:it(x,n).text='\nRarity: UNIQUE\nGrand Spectrum\nRuby\nLimited to: 3\nImplicits: 0\n{tags:resource,life}2% increased Maximum Life per socketed Grand Spectrum\n'
 if anoint:
  h=it(x,4);h.text=re.sub(r'(?m)^\{enchant\}Allocates .+$','{enchant}Allocates '+anoint,h.text)
 if merge:
  for k in (2,3,7,13,19,22,23,24,30,31):
   a=it(x,k);b=it(E.parse(base/(merge+'.xml')).getroot(),k)
   if a is not None and b is not None:a.text=b.text
  x.find('Tree/Spec/Overrides/AttributeOverride').attrib.update(E.parse(base/(merge+'.xml')).find('Tree/Spec/Overrides/AttributeOverride').attrib)
 return x
def emit(src,flower=False,pal=False,arm=False,spec=0,anoint=None,merge=None):
 d=dict(src=src,flower=flower,pal=pal,arm=arm,spec=spec,anoint=anoint,merge=merge);x=alter(**d);raw=E.tostring(x);h=hashlib.sha256(raw).hexdigest()
 if h in seen:return
 seen.add(h);id='C'+f'{len(manifest):03d}';(dst/(id+'.xml')).write_bytes(raw);manifest.append(dict(id=id,sha256=h,**d))
for src in ['A000','A011','A022','A033','A044','A055']:
 for flower in (False,True):
  for spec in (0,3):
   emit(src,flower=flower,spec=spec)
  for an in ('Jack of all Trades','Volcanic Skin','Rock Solid','Vampiric Transfusion','Holography'):
   if an=='Holography':continue
   emit(src,flower=flower,anoint=an)
for src in ['A000','A011']:
 for merge in ['A033','A044','A055']:
  for flower in (False,True):
   for spec in (0,3):emit(src,flower=flower,arm=True,spec=spec,merge=merge)
 for p in (False,True):
  for an in (None,'Jack of all Trades','Illuminated Crown'):
   emit(src,flower=True,pal=p,arm=True,anoint=an)
(dst.parent/'Method/wave2.json').write_text(json.dumps(manifest,indent=1));print(len(manifest))
