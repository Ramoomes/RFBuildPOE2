import re,json,sys,pathlib,xml.etree.ElementTree as E,hashlib,itertools
P=pathlib.Path(sys.argv[1]);m=[];seen=set()
def it(x,i):return x.find(f"Items/Item[@id='{i}']")
def geo(src,quality,heart,aff=None,ent=False,tower=False):
 x=E.parse(P/(src+'.xml')).getroot()
 if quality:
  b=it(x,9);assert 'Catalyst:' not in b.text
  b.text=b.text.replace('Amethyst Ring','Amethyst Ring\nCatalyst: Xoph\'s\nCatalystQuality: '+str(quality))
 if heart:it(x,15).text=re.sub(r'60% increased (Armour|Energy Shield) from Equipped Body Armour','+1% to all Maximum Elemental Resistances',it(x,15).text)
 if aff:
  b=it(x,18);b.text=re.sub(r'Moderate \w+ Affinity','Moderate '+aff+' Affinity',b.text)
 if ent:
  # Entropy stack: native tags from the real implicit/explicit mod, never mark unlike runes/augments.
  b=it(x,18);b.text=re.sub(r'Greater \w+ Affinity','Greater Entropy Affinity',b.text)
  for i in [2,3,7,8,9,13]:
   b=it(x,i)
   if 'Vigil\'s Shelter' in b.text:
    if tower:b.text=b.text.replace('{tags:fire}+45% to Fire Resistance','{tags:chaos,resistance,chaos_resistance}+27% to Chaos Resistance')
   if i==7 and 'Chaos Resistance' not in b.text:
    b.text=b.text.replace('{tags:life,resource}29 Life Regeneration per second','{tags:chaos,resistance,chaos_resistance}+27% to Chaos Resistance')
   b.text=re.sub(r'(?m)^\+27% to Chaos Resistance$','{tags:chaos,chaos_resistance,resistance}+27% to Chaos Resistance',b.text)
 return x
def add(src,q=0,h=False,aff=None,ent=False,tower=False):
 d=dict(source=src,quality=q,heart=h,aff=aff,entropy=ent,chaosShield=tower);x=geo(src,q,h,aff,ent,tower);raw=E.tostring(x);hx=hashlib.sha256(raw).hexdigest()
 if hx in seen:return
 seen.add(hx);id='D'+f'{len(m):03d}';(P/(id+'.xml')).write_bytes(raw);m.append(dict(id=id,sha256=hx,**d))
for src in ['C002','C008','A011','A022','A033','A044','A055','C024','C036','C048','C060']:
 for q in (0,10,20):
  if q:add(src,q)
  if src.startswith('A') and src!='A011':
   for aff in ('Vitae','Scorching'):
    add(src,q,True,aff)
    if q!=10:add(src,q,True,aff,True,True)
for src in ['A044','A055','A033']:
 for tower in (False,True):
  add(src,0,True,'Scorching',True,tower)
(P.parent/'Method/wave3.json').write_text(json.dumps(m,indent=1));print(len(m))
