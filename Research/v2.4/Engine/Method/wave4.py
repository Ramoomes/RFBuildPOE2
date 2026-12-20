from pathlib import Path
import xml.etree.ElementTree as E,sys,re,json,hashlib,itertools
P=Path(sys.argv[1]);M=[];seen=set()
def it(x,k):return x.find(f"Items/Item[@id='{k}']")
def build(src,dd,ii,mega,area):
 x=E.parse(P/(src+'.xml')).getroot()
 if dd or ii:
  # Jack of all Trades scales the lowest attribute; change only actually allocated selectable travel nodes. Never add passives.
  o=x.find('Tree/Spec/Overrides/AttributeOverride');z={k:o.get(k).split(',') for k in ['strNodes','intNodes','dexNodes']}
  for k,n in [('dexNodes',dd),('intNodes',ii)]:
   for _ in range(n):
    h=z['strNodes'].pop();assert h in x.find('Tree/Spec').get('nodes').split(',');z[k].append(h)
  for k,r in z.items():o.set(k,','.join(r))
 if mega:
  j=it(x,16)
  a,b=mega;j.text=j.text.replace('Allocates '+a+'\n','Allocates '+b+'\n')
 if area:
  ix=[22,23,24,30,31,19,50,51,52,53,54,55]
  for k in ix[:area]:
   b=it(x,k)
   if b is None or 'Rarity: RARE' not in b.text:continue
   if ('Emerald' in b.text or 'Sapphire' in b.text) and ('12% increased Elemental Damage' in b.text or '12% increased Ignite Magnitude' in b.text):
    b.text=b.text.replace('Emerald','Sapphire').replace('12% increased Elemental Damage','6% increased Area of Effect').replace('12% increased Ignite Magnitude','6% increased Area of Effect').replace('9% increased Duration of Ignite, Shock and Chill on Enemies','9% increased Duration of Damaging Ailments on Enemies')
 return x
def add(src,dd=0,ii=0,mega=None,area=0):
 d=dict(source=src,dex_from_str=dd,int_from_str=ii,mega=mega,aoe_sapphire_count=area);x=build(src,dd,ii,mega,area);raw=E.tostring(x);h=hashlib.sha256(raw).hexdigest()
 if h in seen:return
 seen.add(h);id='E'+f'{len(M):03d}';(P/(id+'.xml')).write_bytes(raw);M.append(dict(id=id,sha256=h,**d))
for src in ['D001','D003','C042','C054']:
 for dd,ii in [(5,0),(9,0),(11,3),(14,5),(16,7)]:
  for mega in [None,('Burning Nature','Fast Acting Toxins'),('Burning Nature','Stopping Power')][:2]:
   add(src,dd,ii,mega)
for src in ['A011','A022','A033','D018','A044','D003']:
 for a in [2,4,6,9,12]:
  add(src,area=a)
(P.parent/'Method/wave4.json').write_text(json.dumps(M,indent=1));print(len(M))
