"""One axis per fixture: same stage, skills and Spec. No market requests, buying or crafting."""
from pathlib import Path
import xml.etree.ElementTree as X,json,sys,copy,re
W=Path(__file__).resolve().parent;d=W/'private_gear';d.mkdir(exist_ok=True);sel,arc=map(Path,sys.argv[1:3])
for l in range(45,91,5):
 source=next(sel.rglob(f'Kitava-v41-L{l:03}.xml'))
 if l in(70,80):source=W/'private_natural'/('L70_damage_5.xml' if l==70 else 'L80_balanced_5.xml')
 for name in ['base','second_body','second_rebirth','second_chaos','ornate_min']+(['archived_shield'] if l>=65 else []):
  if name=='ornate_min' and l!=70:continue
  x=X.parse(source);it=x.find('Items');armor=it.find("Item[@id='1']");assert armor.text.strip().startswith('Rarity: NORMAL\n');t=armor.text
  if name.startswith('second_'):
   rune,implicit={'second_body':('Body Rune','+60 to maximum Life'),'second_rebirth':('Rebirth Rune','Regenerate 0.4% of maximum Life per second'),'second_chaos':('Soul Core of Tacati','+13% to Chaos Resistance')}[name]
   t=t.replace('Sockets: S\n','Sockets: S S\n').replace('Rune: Greater Body Rune\n','Rune: Greater Body Rune\nRune: '+rune+'\n');t=re.sub(r'Implicits: (\d+)\n',lambda m:'Implicits: '+str(1+int(m[1]))+'\n{enchant}{rune}'+implicit+'\n',t)
  elif name=='ornate_min':
   assert 'Heavy Plate' in t;t=t.replace('Heavy Plate','Ornate Plate').replace('Implicits: 1','Implicits: 2').strip()+'\nRegenerate 1.5% of maximum Life per second\n'
  elif name=='archived_shield':
   y=X.parse(next((arc/'PoB_Practical').rglob(f'*L{l:03}-Shield.xml')));don=y.find('Items')
   for slot in ('Weapon 1','Weapon 2'):
    yslot=don.find(f"ItemSet/Slot[@name='{slot}']");i=yslot.get('itemId');src=don.find(f"Item[@id='{i}']");old=it.find(f"Item[@id='{i}']")
    if old is None:it.insert(0,copy.deepcopy(src))
    else:old.text=src.text
    cur=it.find(f"ItemSet/Slot[@name='{slot}']")
    if cur is None:it.find('ItemSet').append(copy.deepcopy(yslot))
    else:cur.set('itemId',i)
   for g in x.findall('Skills/SkillSet/Skill'):
    if 'Searing Touch' in str(g.get('source')):g.set('enabled','false')
  armor.text=t;x.write(d/f'L{l:03}_{name}.xml',encoding='utf-8',xml_declaration=True)
