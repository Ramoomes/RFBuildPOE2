from variants import *
def dver(l):
 t=version(l,'Long')
 op=get(t,'Overwhelming Presence');op[1]=cp(get(tree('PalmWide90'),'Overwhelming Presence')[-1])
 return t
if __name__=='__main__':
 for l in (85,90,95,100):
  triple(dver(l),'D'+str(l),True)
  for fam in ['C','D']:
   t=version(l) if fam=='C' else dver(l)
   save(t,fam+str(l)+'_I_castCheck',1,True,False,True)
 for l in (90,95):
  t=version(l)
  a=item(t,9);src=item(tree('Spirit90'),9)
  t.find('Items').remove(a);t.find('Items').insert(0,cp(src))
  op=get(t,'Overwhelming Presence');op[:]=cp(list(get(tree('Spirit90'),'Overwhelming Presence')))
  triple(t,'H'+str(l),True)
 for l in (85,95):
  for k,t in [('Map',tree('Map'+str(l))),('Dual',version(l))]:
   if k=='Map':
    a=item(t,9);a.text=a.text.replace('Level 19 Radiance','Level 20 Radiance')if l==95 else a.text
   else:
    if l==95:item(t,9).text=item(t,9).text.replace('Level 19 Radiance','Level 20 Radiance')
   save(t,'Base'+k+str(l))
  for k in ('noCurse','half','crit','more','stacks','LongRF','narrow','NoShield'):
   t=version(l)
   if k=='noCurse':get(t,'Blasphemy').set('enabled','false')
   if k=='half':config(t,customMods='50% less Life Recovery Rate')
   if k=='crit':config(t,enemyCritChance=100,enemyCritDamage=100)
   if k=='more':config(t,customMods='20% increased Damage taken')
   if k=='stacks':config(t,multiplierWitheredStackCount=3)
   if k in ('LongRF','narrow'):get(t,'Radiance')[:]=cp(list(get(tree('Long85'if k=='LongRF'else 'Wide85'),'Radiance')))
   if k=='NoShield':slot(t,'Weapon 2 Swap',0)
   save(t,k+str(l),2 if k=='NoShield' else 1)
 for n,t in [('M',tree('Map85')),('P',tree('Palm85')),('A',tree('Map95')),('B',tree('Palm100'))]:
  save(t,'ctl'+n)
