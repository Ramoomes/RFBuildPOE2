"""Locked same-shell Ashcaller/Runeseeker/TST package tests; original archives never written."""
import argparse,copy,hashlib,json,xml.etree.ElementTree as E,zipfile
from pathlib import Path
a=argparse.ArgumentParser();a.add_argument('--v33',type=Path,required=True);a.add_argument('--v31',type=Path,required=True);a.add_argument('--out',type=Path,required=True);a=a.parse_args();a.out.mkdir(parents=True,exist_ok=True)
FILES={
 'L75_Staff':('v33','Adaptive_Progression/02_Starting_Maps/Kitava-Adaptive-L075.xml'),
 'L75_Shield':('v33','Adaptive_Progression/02_Starting_Maps/Kitava-Adaptive-L075-Shield.xml'),
 'L100_20':('v31','Presets/v3.1/BR31_Shield_F4_Long.xml'),
 'L100_H117':('v31','Presets/v3.1/BR31_H117_R5Greater_Int.xml'),
}
def slot(x,name):return x.find('Items/ItemSet/Slot[@name="%s"]'%name)
def item(x,name):
 n=slot(x,name)
 if n is None or n.get('itemId')=='0':return None
 return x.find('Items/Item[@id="%s"]'%n.get('itemId'))
data={}
for k,(z,n) in FILES.items():
 with zipfile.ZipFile(getattr(a,z)) as f:data[k]=f.read(n)
x={k:E.fromstring(b) for k,b in data.items()}
TST=item(x['L75_Staff'],'Weapon 1').text
WAND=item(x['L100_H117'],'Weapon 1').text
# Stale folded parser annotation on old visual fixture (not active on Smith) is not a real modifier.
WAND=WAND.replace('Bonded: 380% increased Ignite Magnitude','Bonded: 300% increased Ignite Magnitude')
assert 'The Searing Touch' in TST and "Runeseeker's Call" in WAND
assert WAND.count('Rune: Greater Desert Rune')==5 and '100% increased effect of Socketed Runes' in WAND
def test(name,shell,weapon,offhand,assign_int=False):
 root=copy.deepcopy(x[shell]);item(root,'Weapon 1').text={'TST':TST,'5G':WAND,'Ash':item(x['L100_20'],'Weapon 1').text}[weapon]
 if not offhand:
  n=slot(root,'Weapon 2')
  if n is not None:root.find('Items/ItemSet').remove(n)
 elif weapon=='TST':raise RuntimeError('illegal TST and shield')
 if assign_int:
  ov=root.find('Tree/Spec/Overrides/AttributeOverride');ss=ov.get('strNodes').split(',');ii=ov.get('intNodes').split(',');chosen=['2847','2864','8406','8600','13279','15182'];assert set(chosen)<=set(ss)
  ov.set('strNodes',','.join(i for i in ss if i not in chosen));ov.set('intNodes',','.join(ii+chosen))
 # Only pure Radiance measured, all shell sustain skills unchanged. Explicitly remove stale Solar Orb when not supplied by weapon.
 for ss in root.findall('Skills/SkillSet'):
  for s in list(ss):
   if weapon!='TST' and ('Solar Orb' in (s.get('label') or '') or 'The Searing Touch' in (s.get('source') or '')):ss.remove(s)
 for tag in ['Tree/Spec','Skills/SkillSet','Items/ItemSet','Config/ConfigSet']:
  n=root.find(tag)
  if n is not None:n.set('title',name)
 root.find('Notes').text=f'v3.4 tied package test {name}. Not a recommended acquisition. Same tree/skills/armor within the compared shell; only weapon(s) changed.'
 b=E.tostring(root,encoding='utf-8',xml_declaration=True);(a.out/f'{name}.xml').write_bytes(b)
 return {'id':name,'shell':shell,'weapon':weapon,'shield_equipped':offhand,'attribute_only_reallocation':assign_int,'source_references':{k:{'archive':FILES[k][0],'entry':FILES[k][1],'input_sha256':hashlib.sha256(data[k]).hexdigest()} for k in {shell,'L75_Staff','L100_H117','L100_20'}},'fixture_sha256':hashlib.sha256(b).hexdigest()}
out=[
 test('V34_L75_TST','L75_Staff','TST',False),
 test('V34_L75_AshShield','L75_Shield','Ash',True),
 test('V34_ShieldShell_TST','L100_20','TST',False),
 test('V34_ShieldShell_AshShield','L100_20','Ash',True),
 test('V34_ShieldShell_5GShield','L100_20','5G',True),
 test('V34_ShieldShell_5GShield_INT','L100_20','5G',True,True),
 test('V34_H117_TST','L100_H117','TST',False),
 test('V34_H117_AshShield','L100_H117','Ash',True),
 test('V34_H117_5GShield','L100_H117','5G',True),
]
(a.out/'manifest.json').write_text(json.dumps(out,indent=2))
