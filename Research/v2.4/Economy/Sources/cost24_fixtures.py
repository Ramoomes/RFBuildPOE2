#!/usr/bin/env python3
"""Generate separable market sensitivity probes, never edit an input XML."""
import argparse, hashlib, json, re, xml.etree.ElementTree as ET, base64,zlib
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('v23',type=Path,help='v2.3 extracted ZIP root')
p.add_argument('out',type=Path)
a=p.parse_args(); out=a.out
out.mkdir(parents=True,exist_ok=True)
D=a.v23/'Research/v2.3/Global/Finalists'
P=a.v23/'Market/Progression/Replay'
baselines={'Gold100':P/'Route-Gold100-L100.xml','D2':P/'Route-D2_sockets-L100.xml','D5':P/'Route-D10_reuse_final-L100.xml',**{k:D/(k+'.xml') for k in ('Q048','S024','S017','S029','T018','T006')}}
for k,v in list(baselines.items()):
 if not v.exists():
  alt=a.v23.parent/'new/Global/Finalists'/v.name
  if alt.exists(): baselines[k]=alt
def sha(z):return hashlib.sha256(z).hexdigest()
def load(k):return ET.parse(baselines[k])
def item(root,i):return next(e for e in root.findall('Items/Item') if e.get('id')==str(i))
def setslot(root,k,i):
 for s in root.findall('Items/ItemSet/Slot'):
  if s.get('name')==k:s.set('itemId',str(i))
def remods(text, regex, transform):
 return '\n'+'\n'.join(transform(x) if re.search(regex,x) else x for x in text.strip().splitlines())+'\n'
ordinary_cloak=json.loads((Path(__file__).parent/'raw/ninja_UniqueArmours.json').read_text())
assert any(x['detailsId']=='cloak-of-flame-silk-robe' for x in ordinary_cloak['lines'])
ash=load('Gold100');base=load('D2'); med=load('D5')
def ash_tpl(root,qty):
 t=item(ash,5).text
 if qty==0: t=t.replace('Sockets: S\n','').replace('Rune: Greater Desert Rune\n','').replace('Implicits: 3','Implicits: 2').replace('{enchant}{rune}Gain 16% of Damage as Extra Fire Damage\n','')
 if qty==2: t=t.replace('Sockets: S\n','Sockets: S S\n').replace('Rune: Greater Desert Rune\n','Rune: Greater Desert Rune\nRune: Greater Desert Rune\n').replace('Gain 16% of Damage','Gain 32% of Damage')+'Corrupted\n'
 item(root,5).text=t
def cloak(root,runes=False):
 t='''Rarity: UNIQUE
Cloak of Flame
Silk Robe
Quality: 20
LevelReq: 22
{runebody}Implicits: {n}
{aug}+36 to maximum Energy Shield
+45% to Fire Resistance
40% reduced Ignite Duration on you
50% of Physical Damage taken as Fire Damage
25 to 35 Fire Thorns damage
'''
 item(root,1).text='\n'+t.format(runebody='Sockets: S S\nRune: Greater Body Rune\nRune: Greater Body Rune\n' if runes else '',n=1 if runes else 0,aug='{enchant}{rune}+150 to maximum Life\n' if runes else '')
def amulet(root,k):
 if k in (2,4):
  item(root,6).text=item(ash if k==2 else med,6).text
  return
 item(root,6).text='''\nRarity: UNIQUE
Beacon of Azis
Solar Amulet
LevelReq: 30
Implicits: 1
+12 to Spirit
30% increased Light Radius
'''
 # use exact definition below instead of a speculative truncated stat card
 item(root,6).text=Path(__file__).with_name('Source_Beacon_PoB.txt').read_text()
def ring(root,mode):
 if mode=='ordinary':item(root,8).text=item(base,8).text; return
 assert mode=='bf100'
 t=item(root,9).text.replace('88% increased Ignite','100% increased Ignite').replace('63% reduced Ignite','60% reduced Ignite')
 item(root,9).text=t
def boots(root,mode):
 if mode=='normal':
  item(root,2).text=item(base,2).text
 else:
  item(root,2).text='\nRarity: UNIQUE\nSeven-League Step\nFeatherweight Boots\nImplicits: 0\n40% increased Movement Speed\n'
def removevoices(root):
 x=root.find('Tree/Spec/Sockets')
 assert x is not None
 for n in list(x):
  if n.get('itemId') in ('21','30','31','22','23','24'):x.remove(n)
def noflaskjewels(root):
 raise NotImplementedError
fixtures=[]
def export(origin,k,changes,label):
 x=load(origin)
 for f in changes:f(x)
 b=ET.tostring(x.getroot(),encoding='utf-8',xml_declaration=True)
 f=out/(k+'.xml');f.write_bytes(b)
 (out/(k+'.pob.txt')).write_text(base64.urlsafe_b64encode(zlib.compress(b,9)).decode().rstrip('=')+'\n')
 fixtures.append(dict(id=k,source=str(baselines[origin].relative_to(a.v23)) if baselines[origin].is_relative_to(a.v23) else baselines[origin].name,baseline=origin,input_sha256=sha(baselines[origin].read_bytes()),xml_sha256=sha(b),description=label))
f=lambda g,*args:lambda x:g(x,*args)
for k in ['Gold100','D2','D5','Q048','S024','S017','S029','T018','T006']:
 export(k,k,[],'control')
for j in range(3):
 for cr in (False,True):
  for A in (2,4):
   export('D2',f'Basic_Ash{j}_Cloak{int(cr)}_FF{A}',[f(ash_tpl,j),f(amulet,A),*([f(cloak,True)] if cr else [])],'Ashcaller sockets × ordinary 50% conversion × Fireflower levels; rare pieces unchanged from documented historical control')
for j in (0,1,2):
 for origin in ('Q048','S024','S017','T018'):
  export(origin,f'{origin}_Ash{j}',[f(ash_tpl,j)],'weapon only; remaining expensive pieces unchanged (not a budget basket)')
for origin in ('Q048','S024','S017'):
 for Cr in (False,True):
  for Md in (2,4):
   export(origin,f'{origin}_Ash2_FF{Md}_Cloak{int(Cr)}',[f(ash_tpl,2),f(amulet,Md),*([f(cloak,True)] if Cr else [])],'plain 50% Cloak optional; prioritize maximum resistances after replacing')
for mode,change in [
 ('plainRing', f(ring,'ordinary')),
 ('plainBoots', f(boots,'normal')),
 ('speedBoots', f(boots,'speed')),
 ('plainRingBoots',lambda x:(ring(x,'ordinary'),boots(x,'normal'))),
 ('noVoices',removevoices),
 ('nearPerfectBF',f(ring,'bf100')),]:
 for origin in ('Q048','S024','D2'):
  if mode=='noVoices' and origin=='D2':continue
  export(origin,f'{origin}_{mode}',[change],f'one factor probe: {mode}')
def drop_special(root,mode):
 # Remove premium socketed modifiers, not replace them with imaginary free lines.
 item(root,3).text=item(base,3).text
 item(root,4).text=item(base,4).text
 if mode>=1:
  item(root,2).text=item(base,2).text
  item(root,7).text=item(base,7).text
  item(root,8).text=item(base,8).text
 if mode>=2:
  item(root,13).text=item(base,13).text
 def downgrade_jewel(z):
  if z.get('id') in ('19','20'):
   # Two modest known rolled prefixes; no double maximum 4-mod rare.
   z.text="\nRarity: RARE\nStarter jewel\nEmerald\nImplicits: 0\n8% increased Elemental Damage\n8% increased Magnitude of Ailments you inflict\n"
 for jel in root.findall('Items/Item'):downgrade_jewel(jel)
 socket=root.find('Tree/Spec/Sockets')
 assert socket is not None
 for z in list(socket):
  i=z.get('itemId')
  if i in ('15','16','17','18','21','30','31','22','23','24'):socket.remove(z)
for origin in ('Q048','S024','S029'):
 for mode in range(3):
  for cr in (False,True):
   for alev in (2,4):
    export(origin,f'Mid_{origin}_G{mode}_C{int(cr)}_FF{alev}',[f(ash_tpl,1),f(amulet,alev),f(drop_special,mode),*([f(cloak,True)] if cr else [])],'substitute removed premium wand, helmet, gloves, and jewels; additional gearing downgrades tested against legal, resist and spirit gates')
def repair_int(root,count):
 o=root.find('Tree/Spec/Overrides/AttributeOverride')
 st=o.get('strNodes','').split(','); it=o.get('intNodes','').split(',')
 assert len(st)>count and not (set(st[:count])&set(it))
 o.set('strNodes',','.join(st[count:]));o.set('intNodes',','.join(it+st[:count]))
def repair_fire(root):
 # Keep the resistance affix and its rarity slot; 36->40 test still within generic rolls.
 it=item(root,3)
 it.text=it.text.replace('+36% to Fire Resistance','+40% to Fire Resistance')
for origin in ('Q048','S024','S029'):
 for mode in (0,2):
  for cr in (False,True):
   for alev in (2,4):
    count={'Q048':4,'S024':8 if mode==0 else 4,'S029':14 if mode==0 else 10}[origin]
    export(origin,f'Repair_{origin}_G{mode}_C{int(cr)}_FF{alev}',[f(ash_tpl,1),f(amulet,alev),f(drop_special,mode),f(repair_int,count),*([f(cloak,True)] if cr else [])],'free passive attribute reassignment on cheaper kit; no paid respec model, not a new market quote')
for j in range(3):
 export('D2',f'Repair_Basic_Ash{j}_Cloak_FF2',[f(ash_tpl,j),f(cloak,True),repair_fire],'repair ordinary Cloak fire cap with +4 roll on glove')
for origin in ('Q048','S024','S017','T018'):
 for what,cs in [('noVoices_Ash1',[removevoices,f(ash_tpl,1)]),('noVoices_Ash1_FF4',[removevoices,f(ash_tpl,1),f(amulet,4)]),('noVoices_Ash1_FF4_ordinaryCloak',[removevoices,f(ash_tpl,1),f(amulet,4),f(cloak,True)])]:
  if what.endswith('ordinaryCloak') and origin=='T018':continue
  export(origin,f'Joint_{origin}_{what}',cs,'major equipment cost omissions; test jointly, not additive')
def use_observed_FF4_chakra(z):
 hist=a.v23/'Market/Replay_Select/A006--Observed-L4-ChakraofSight.xml'
 h=ET.parse(hist); v=next(t for t in h.findall('Items/Item') if t.text and t.text.strip().splitlines()[1]=='Fireflower')
 assert '+4 to Level of all Fire Skills' in v.text and 'Allocates Chakra of Sight' in v.text and 'Corrupted' not in v.text
 item(z,6).text=v.text
for origin in ('S024','S017','Q048'):
 for c in (0,1):
  for j in (1,2):
   export(origin,f'Anoint_{origin}_Ash{j}_C{c}_noVoices',[removevoices,f(ash_tpl,j),use_observed_FF4_chakra,*([f(cloak,True)] if c else [])],'historical exact clean +4 Fireflower, genuine Chakra recipe; no fresh specific amulet quote')
(out.parent/'Fixture_Manifest.json').write_text(json.dumps(fixtures,indent=2)+'\n')
print('fixtures',len(fixtures))
