from route import *
for l in (85,100):
 for key,name,mod in [('Egrin','Idol of Egrin','Enemies you Curse take 6% increased Damage'),('Tacati',"Tacati's Soul Core of Affliction",'Enemies you Curse have -5% to Chaos Resistance'),('Life','Perfect Body Rune','+90 to maximum Life')]:
  t=profile(l,asc=l>85,ench='Lay Siege');a=t.find('.//Item[@id="9"]')
  a.text=a.text.replace('Lesser Body Rune',name).replace('+30 to maximum Life',mod)
  if key!='Life':
   a.text=re.sub(r'(?m)^.*Bonded: .*\n','',a.text).replace('Implicits: 4','Implicits: 2')
   for m in a:m.set('id',str(int(m.get('id'))-2))
  if key=="Egrin":
   a[:]=[];a.text=re.sub(r"\{range:[^}]+\}","",a.text).replace("(80-100)","81").replace("(30-50)","30").replace("(25-35)","31")
  save(t,key+str(l),trial=False)
 for mode in ('None','Pinnacle'):
  for fire in (False,True):
   t=profile(l,asc=l>85,ench='Lay Siege',code='C1 -W V2'if fire else 'C2')
   if fire:
    a=t.find('.//Item[@id="14"]');a[:]=[];a.text="""
Rarity: RARE
Model
Amethyst Ring
Implicits: 1
+10% to Chaos Resistance
30% increased Fire Damage
+120 to maximum Life
20% increased Mana Regeneration Rate
15% increased Light Radius
"""
    skill(t,B)[1]=gem('Elemental Weakness',17,20)
   config(t,enemyIsBoss=mode)
   for fb in (False,True):save(t,'pure_'+str(l)+mode+('Fire' if fire else 'BF')+('_FB' if fb else ''),fb)
