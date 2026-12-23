import csv,itertools,sys,xml.etree.ElementTree as E
from pathlib import Path
P=Path(sys.argv[1] if len(sys.argv)>1 else '/tmp/kitava-v22');O=P/'root/Engine/Cross_Replay';O.mkdir(parents=True,exist_ok=True)
items={'map370':'gear/xml/L0036.xml','physical':'gear/xml/N0002.xml','phyoff':'gear/xml/N0012.xml','compact':'gear/xml/L0061.xml','cloaklong':'gear/xml/N0068.xml','cloakcompact':'gear/xml/N0066.xml'}
Q=P/'prior/Research/v2.1/Optimizer/Finalists/E0031.xml'
def item(r,slot):
 n=r.find(f'Items/ItemSet/Slot[@name="{slot}"]')
 return r.find(f'Items/Item[@id="{n.get("itemId")}"]')
out=[]
for b,d in items.items():
 for blood,ring,staff in itertools.product(('none','left','right'),('none','30_all','60_drop_life','60_drop_fire'),('observed','perfect-model')):
  if staff=='perfect-model' and (ring=='none' or blood=='none'):continue
  if ring=='none' and blood=='none' and staff=='observed':continue
  r=E.parse(P/d).getroot();a=item(r,'Ring 1');c=item(r,'Belt');w=item(r,'Weapon 1')
  if blood!='none':
   assert c.text.count('+35 to Strength')==1
   c.text=c.text.replace('{tags:attribute}+35 to Strength',f'{{tags:conquerors_vampire_mod}}20% increased bonuses gained from {blood} Equipped Ring')
  if ring!='none':
   assert 'Gloam Ring' in a.text and 'Implicits: 2' in a.text
   if ring=='60_drop_life':a.text=a.text.replace('+125 to maximum Life\n','')
   if ring=='60_drop_fire':a.text=a.text.replace('{tags:fire}40% increased Fire Damage\n','')
   q=a.text.splitlines();j=q.index('Implicits: 2');q[j]='Implicits: 3'
   q.insert(j+3,'{corrupted}{tags:damage}'+str(30 if ring=='30_all' else 60)+'% increased Damage')
   q.append('Corrupted');a.text='\n'.join(q)+'\n'
  if staff!='observed':w.text=item(E.parse(Q).getroot(),'Weapon 1').text
  name=f'Cross_{b}_{blood}_{ring}_{staff}'
  (O/f'{name}.xml').write_bytes(E.tostring(r,encoding='utf-8',xml_declaration=True))
  out.append([name,d,blood,ring,staff])
with (O/'Manifest.csv').open('w',newline='',encoding='utf-8-sig') as f:
 w=csv.writer(f);w.writerow(['ID','base','blood','corruption_and_sacrifice','runes']);w.writerows(out)
print(len(out))
