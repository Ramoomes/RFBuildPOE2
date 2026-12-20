from pathlib import Path
import sys,re,xml.etree.ElementTree as E,json,copy
P=Path(sys.argv[1] if len(sys.argv)>1 else '/tmp/kitava-v22')
old=P/'prior'
out=P/'root'/'Guide'/'Replay';out.mkdir(exist_ok=True,parents=True)
gear=P/'root'/'Engine'/'Replay';gear.mkdir(exist_ok=True,parents=True)
G=(P/'engine-live/src/Data/Gems.lua').read_text()
def gem(name):
 for mid,body in re.findall(r'\["(Metadata/Items/Gems/[^"]+)"\] = \{\n(.*?)\n\t\},',G,re.S):
  kv=dict(re.findall(r'\b(name|grantedEffectId|variantId) = "([^"]+)"',body))
  if kv.get('name')==name:
   return dict(nameSpec=name,gemId=mid,skillId=kv['grantedEffectId'],variantId=kv['variantId'],level='1',quality='0',enabled='true')
 raise KeyError(name)
def slot(r,k):return r.find(f'Items/ItemSet/Slot[@name="{k}"]')
def item(r,k):return r.find(f'Items/Item[@id="{slot(r,k).get("itemId")}"]')
def fix(r):
 w=item(r,'Weapon 1')
 if '\nThe Searing Touch\n' in w.text:
  w.text=re.sub(r'\b\d+% more Spell Fire Damage','58% more Spell Fire Damage',w.text)
  w.text=re.sub(r'\b\d+% increased Cast Speed','15% increased Cast Speed',w.text)
  assert sum(map(int,re.findall(r'Gain (\d+)% of Damage as Extra Fire Damage',w.text)))==24
 h=item(r,'Helmet');h.text=re.sub(r'\d+% increased Evasion Rating','98% increased Evasion Rating',h.text)
 b=item(r,'Body Armour')
 if "\nEdyrn's Tusks\n" in b.text and 'Sockets:' not in b.text:b.text=b.text.replace('Implicits: 0','Sockets: S S\nImplicits: 0')
 return r
def save(r,p):p.write_bytes(E.tostring(r,encoding='utf-8',xml_declaration=True))
for l in (16,20,25,30,35,40,45,50,55,60,65):
 for kind in ('OwnedNormal','Edyrn120','EdyrnResistTargets','Utility'):
  p=old/f'Guide/v2.1/Campaign_and_Sprint/Replay/L{l}_{kind}.xml'
  if p.exists():save(fix(E.parse(p).getroot()),out/f'L{l}_{kind}_v22.xml')
 p=(out/f'L{l}_OwnedNormal_v22.xml')
 if l in (45,55,65) and p.exists():
  r=E.parse(p).getroot(); skill=r.find('Skills/SkillSet/Skill')
  # Change one support per variant, preserve slot counts.
  for rep in ('Eternal Flame II','Swift Affliction II','Ignite Proliferation','Searing Flame III'):
   q=copy.deepcopy(r); st=q.find('Skills/SkillSet/Skill')
   if any(z.get('nameSpec')==rep for z in st.findall('Gem')):continue
   try: el=gem(rep)
   except KeyError: continue
   old1=next((z for z in st.findall('Gem') if z.get('nameSpec','').startswith('Ignite ') and z.get('nameSpec')!='Ignite Proliferation'),None)
   if old1 is not None:old1.attrib.clear();old1.attrib.update(el);save(q,out/f'L{l}_Swap_{rep.replace(" ","_")}_v22.xml')
for k in ('E-FF2-OwnedStaff','E-FF2Bare','E-FF2','G-FF2-NoLegacy','G-FF4-OwnedStaff','E-FF4-OwnedStaff','G-FF4-NoLegacy-Body-Scouring'):
 p=old/f'Market/v2.1/Replay/{k}.xml'
 if p.exists():save(fix(E.parse(p).getroot()),gear/f'{k}_exact_v22.xml')

E0=E.parse(old/'Presets/v2.1/H019_E0027.xml').getroot()
ndata=json.loads((P/'engine-live/src/TreeData/1_0/tree.json').read_text())['nodes']
spec=E0.find('Tree/Spec'); nd0=spec.get('nodes').split(',')
print('Masterwork group',[(n,ndata[n]['name']) for n in nd0 if n in ndata and ndata[n].get('group')==ndata['9988']['group'] and ndata[n].get('ascendancyName')])
# Skin chassis: source explicit; retain no incompatible Masterwork passives. Replace refunded branch with legal direct + connected asc path candidates from agent's separate topology.
