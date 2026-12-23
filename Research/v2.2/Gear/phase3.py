from phase2 import *
from collections import Counter
D3=[];shaSet=set(x['sha'] for x in defs.values())|set(x['sha']for x in json.load(open(w/'phase2.json')))
def exp(name,g='Mcap',body='cloak',sh='freefire',ring='gloam',dx=6,vk=2,extra=0,s='wide',a='Catalysis',hu='Perfect Body Rune',wp=13,rr=0,bp='keep',shock='no'):
 x=make((g,ring,sh,body,rr,'keep',s,dx,wp));helm(x,a,hu);voices(x,vk,extra)
 if hu=='Legacy of Greymake':
  assert sh in ('sun2','sun');stepback(x,'int',8)
 if ring!='real':
  ii=getit(x,8);ii.text=ii.text.replace('Item Level: 82','Item Level: 82\nCatalyst: Neural\nCatalystQuality: 20').replace('\n15% increased Light Radius','\n{tags:resource,mana}15% increased Light Radius').replace('\n22% increased Mana Regeneration Rate','\n{tags:resource,mana}22% increased Mana Regeneration Rate')
 if bp=='ascArm' and body=='keep':asc(x,[13772],[110])
 if bp=='ascPDR' and body=='keep':asc(x,[61039],[110])
 if bp=='ASCstr' and body=='keep':asc(x,[13772],[49340])
 if bp=='AscRegen' and body=='keep':asc(x,[13772],[8525])
 if sh=='sun':
  # actual unedited Ganja shield; 40% conversion to Int + half crit damage sourced.
  getit(x,13).text=other('Runeseeker-Ganja','Weapon 2')
 edits=semantic(x)
 if name.startswith('own') or name.startswith('noLeg'):
  # Exact +4 non-Legacy previous loadouts for budget comparison; offhand is copied as a pair (+4 + previously-observed shield). No weapon + amulet duplication.
  z=E.parse(pr/'Research/v2.1/Optimizer/Finalists/E0006.xml').getroot()
  for i,ss in [(4,'Helmet'),(5,'Weapon 1'),(6,'Amulet'),(13,'Weapon 2')]:
   orig=getit(z,z.find(f"Items/ItemSet/Slot[@name='{ss}']").get('itemId')).text;getit(x,i).text=orig
  if name.startswith('own'): # match player's actual staff exactly without double counting offhand.
   z=E.parse(next((pr/'Guide/v2.1/Campaign_and_Sprint').rglob('*L65*xml'))).getroot() if False else None
  semantic(x)
 # label eligibility by how the prebuilt object is manipulated separately in manifest.
 data=E.tostring(x);f=hashlib.sha256(data).hexdigest()
 if f in shaSet:return
 id='N%04d'%len(D3);shaSet.add(f);(w/'xml'/(id+'.xml')).write_bytes(data);m=locals().copy();D3.append(dict(id=id,name=name,glove=g,body=body,shield=sh,ring=ring,dx=dx,voices=vk,extraRuby=extra,support=s,notable=a,helmAug=hu,wp=wp,capRubies=rr,ascSwap=bp,semanticTags=edits,sha=f))
for b,sh,r in itertools.product(['cloak','keep'],['freefire','sun2','sun'],['gloam','gloamd','gloamcold']):
 for n in ["Catalysis","Dominus' Providence"]:
  exp('balanced',body=b,sh=sh,ring=r,dx=10 if sh=='sun' else (6 if r!='gloamd' else 0),a=n)
for sh,b,hu,rr in itertools.product(['freefire','sun2'],['cloak','keep'],['Perfect Body Rune','Legacy of Greymake'],[0,1,3]):
 if hu=='Legacy of Greymake' and sh=='freefire':continue
 exp('MEKcapruby',g='MEK',body=b,sh=sh,ring='gloamd',dx=0,a="Fast Acting Toxins",hu=hu,rr=rr)
for v,e,s,gl in itertools.product([2,4],[0,2],['wide','short','compact','mid'],['Mcap','MEK']):
 if e>v-2:continue
 exp('techmap',g=gl,body='cloak',sh='sun2',ring='gloam',dx=0,vk=v,extra=e,s=s,a='Fast Acting Toxins',hu='Legacy of Greymake')
for a in ["Catalysis","Volcanic Skin","Fast Acting Toxins","Explosive Impact","Dominus' Providence","Made to Last"]:
 for b in ['keep','cloak']:
  exp('nolowerelement',body=b,sh='freefire',a=a)
for bp in ['ascArm','ascPDR','ASCstr','AscRegen']:
 exp('rebalance-asc',body='keep',sh='freefire',ring='gloam',bp=bp,a="Dominus' Providence")
for g,body,ring in itertools.product(['Mcap','Ploy'],['cloak','keep'],['gloam','gloamd']):
 exp('noLegacy-basket',g=g,body=body,sh='freefire',ring=ring,dx=6)
(w/'phase3.json').write_text(json.dumps(D3,indent=1));print(len(D3))
