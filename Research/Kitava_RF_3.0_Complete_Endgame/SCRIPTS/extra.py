from route import *
ls='Lay Siege'
for l in [85,90,100]:
 for kind in ['Value','Low']:
  for asc in [True,False]:
   for chant in [ls,'']:
    t=profile(l,kind,asc,chant)
    save(t,'cross_'+kind+str(l)+'_'+str(8 if asc else 6)+('LS'if chant else ''))
for c in ['C1 V1','C1 V2','C2 V2','C1 T V2','C2 V2 T Q1','C2 V2 T Q2 H1','C2 V2 T Q2 H2 P']:
 t=profile(85,asc=False,ench=ls,code=c)
 config(t,customMods='+152 to Spirit')
 save(t,'pool_'+c.replace(' ','_'))
for c,n in [('C1 V1','Helm20'),('C1 V2','Helm25'),('C2 V2','Helm30')]:
 t=profile(85,asc=False,ench=ls,code=c)
 a=t.find('.//Item[@id="9"]')
 a.text=a.text.replace('Implicits: 4','Implicits: 5\n{corrupted}+'+n[-2:]+' to Spirit')+'\nCorrupted'
 for m in a:m.set('id',str(int(m.get('id'))+1))
 save(t,'source_'+n)
for n in ['Profane Commander','The Noble Wolf','Evocational Practitioner']:
 t=profile(85,asc=False,ench=n,code='C1 V1')
 save(t,'source_'+n.replace(' ',''))
for name in ['Searing Flame II','Searing Flame I','Ignite I','Ignite II','Eternal Flame I','Magnified Area I','Swift Affliction I','Fiery Death','Wildfire','Fire Attunement',"Dialla's Desire"]:
 t=profile(85,asc=False,ench=ls)
 s=skill(t,'Radiance')
 i=4 if name in ["Fire Attunement","Fiery Death","Wildfire","Dialla's Desire"] else next((j for j,v in enumerate(names(s)) if v.rsplit(' ',1)[0]==name.rsplit(' ',1)[0]),4)
 s[i]=gem(name);save(t,'link_'+name.replace(' ','').replace("'",""))
for n in ['Free85','Map85','Map100','Palm85','Sac85']:
 u=E.parse('POB/'+n+'.xml').getroot()
 for m in ['Budget','Fast','Boss']:
  for st in [8,10]:
   t=cp(u);fbset(t,m);skill(t,'Flameblast')[0].set('skillStageCount',str(st))
   save(t,'cast_'+n+m+str(st),True)
for name in ['Old85','Ref85','Map85','Palm85','Sac85','Trial85','Map100','Guard100']:
 for enc in ['normal','rare','elite','boss','dry','crit','more','half']:
  u=E.parse('POB/'+name+'.xml').getroot()
  if enc=='dry':skill(u,B).set('enabled','false')
  elif enc=='crit':config(u,enemyCritChance=100,enemyCritDamage=100)
  elif enc=='more':config(u,customMods='20% increased Damage taken')
  elif enc=='half':config(u,customMods='50% less Life Recovery Rate')
  else:config(u,enemyIsBoss='Boss'if enc=='boss'else 'None',enemyChaosResist=dict(normal=0,rare=30,elite=60,boss=30)[enc],conditionEnemyRareOrUnique=enc!='normal')
  save(u,'match_'+name+'_'+enc)
