from route import *
def make(name,*args,**kw):
 t=profile(*args,**kw);save(t,name,trial=False);return t
ls='Lay Siege';cs='Chakra of Sight'
if __name__=='__main__':
 for l in [85,86,90,95,99,100]:
  make('Map'+str(l),l,asc=l!=85,ench=ls)
 for l in [85,90,100]:
  make('Low'+str(l),l,'Low',l!=85)
  make('Plain'+str(l),l,'Value',l!=85)
 for l in [85,100]:
  make('Wide'+str(l),l,asc=l!=85,ench=cs,rad='damage')
  make('Palm'+str(l),l,asc=l!=85,ench=ls,w='Palm')
  make('Sac'+str(l),l,asc=l!=85,ench=ls,w='Sac',code='C1 V2')
  make('Boss'+str(l),l,asc=l!=85,ench=ls,fb='Boss',code='T')
  make('Guard'+str(l),l,'Trade',l!=85,ench=ls)
 make('Trial85',85,asc=True,ench=ls)
 make('Pro100',100,'Pro',ench=ls)
 make('NoGem100',100,'Free')
 make('Idol90',90,ench=ls,w='Sac',rabbit=True,code='C1 T V2')
 make('PalmWide90',90,ench=cs,w='Palm',rabbit=True,code='C1 V1')
 make('Long85',85,asc=False,ench=ls,rad='std')
 t=profile(90,ench=ls,code='C1 V2')
 t.find('.//Item[@id="31"]').text=xml('Asp').find('.//Item[@id="31"]').text
 save(t,'Asp90',trial=False)
 for c in ['C1 -W','C1','V1','C1 -W V2','C1 V1','C2 V2','C1 T V2','C2 T V2','C2 T V2 Q2 H2 P']:
  t=profile(85,asc=False,ench=ls,code=c)
  save(t,'reserve_'+c.replace(' ','_'))
 for n in ['Low','Value','Trade']:
  for l in [85,90,100]:
   t=profile(l,n,l!=85,ench=ls)
   for opt in ['crit','nocurse','half','more','normal','rare','elite','boss','r20','r20cast']:
    u=cp(t)
    if opt=='crit':config(u,enemyCritChance=100,enemyCritDamage=100)
    if opt=='nocurse':skill(u,B).set('enabled','false')
    if opt=='half':config(u,customMods='50% less Life Recovery Rate')
    if opt=='more':config(u,customMods='20% increased Damage taken')
    if opt in ['normal','rare','elite','boss']:config(u,enemyIsBoss='Boss'if opt=='boss'else 'None',enemyChaosResist=dict(normal=0,rare=30,elite=60,boss=30)[opt],conditionEnemyRareOrUnique=opt!='normal')
    if opt.startswith('r20'):
     a=u.find('.//Item[@id="9"]');a.text=a.text.replace('Level 19 Radiance','Level 20 Radiance')
    save(u,'stress_'+n+str(l)+'_'+opt,opt=='r20cast')
