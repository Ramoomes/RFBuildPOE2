from dual import *
def route(l):
 if l<90:return [54911,5084],[20303,23825]
 if l<93:return [25570,37694],[20303,23825]
 return [25570,37694,5084],[17505,52106,10295]
def version(l,kind='C',helmet='Map',pair=None):
 i,ii=route(l)if pair==None else pair
 a=dual(l,i,ii,aura={'T':'T','Vit':'V'}.get(kind,'C'),boss=kind in ['Long','LongT','LongSplit'],helmet=helmet,rabbit=kind in ['Rab','RabV'])
 op=get(a,'Overwhelming Presence')
 if kind=='LongT':
  op[:]=op[:1];groups(a).append(cp(get(tree('Boss85'),'Time of Need')))
 if kind in ['Split','LongSplit','Rab','RabV']:
  im=get(a,'Impurity');im.append(cp(op[1]));op[:]=op[:1]
  if kind=='RabV':
   im[1]=cp(get(tree('Free85'),'Overwhelming Presence')[1]);im.append(cp(get(tree('PalmWide90'),'Overwhelming Presence')[-1]))
  ton=cp(get(tree('Boss85'),'Time of Need'));sets(ton,2);groups(a).append(ton)
 return a
def variant():
 for l in [85,90,95,100]:
  triple(version(l),'C'+str(l),True)
 for l in [85,95]:
  for k in ['Split','RabV','T','Vit','Long']:
   t=version(l,k)
   if k in ['Split','RabV']:triple(t,k+str(l))
   elif k=='Long':save(t,k+str(l)+'_FB',2,True)
   else:save(t,k+str(l)+'_II',2)
 for l in [85,95]:
  for key,I in [('Flam',[5084,52774]),('Chaos',[25570,27572]),('Fire',[25570,37694]),('Dark',[54297,25570])]:
   II=[20303,23825] if l==85 else [52106,10295]
   if l==95:I=I+[54911 if False else 9884];II=[17505,52106,10295]
   save(dual(l,I,II),key+str(l))
 for tag,i in [('Range',[34840,29148,6752,968,45899,21206]),('Light',[34840,29148,11679,7424,1823,25570]),('Both',[25570,27572,37694,5084,52774,9884])]:
  t=dual(95,i,[17505,52106,10295,20303,23825,14342])
  attr=t.find('.//AttributeOverride');attr.set('strNodes',attr.get('strNodes')+''.join(','+str(j)for j in i if node(j)['n']=='Attribute'))
  save(t,tag+'95')
 for n in ['Adonia','HighAsh','NoRune']:
  t=version(85);a=item(t,13)
  if n=='Adonia':
   a[:]=[];a.text="""
Rarity: UNIQUE
Adonia's Ego
Siphoning Wand
Sockets: S
Rune: Greater Desert Rune
Implicits: 3
{enchant}{rune}Gain 16% of Damage as Extra Fire Damage
Grants Skill: Level 15 Power Siphon
Grants Skill: Pinnacle of Power
+150 to maximum Mana
+3 to Level of all Spell Skills
30% increased Cast Speed
-10% to all Elemental Resistances per Power Charge
+1 to Maximum Power Charges
"""
   for k in ['Burning Effigy','Spirit of Ngamahu']:groups(t).remove(get(t,k))
  if n=='HighAsh':
   a.text=a.text.replace('{range:0.6}(49-59)%','59%')
   for e in a:
    if e.get('id')=='6':e.set('range','1')
  if n=='NoRune':a.text=a.text.replace('Gain 16% of Damage as Extra Fire Damage','Gain 0% of Damage as Extra Fire Damage').replace('Rune: Greater Desert Rune','Rune: None')
  save(t,n,2,True)
 for boss in [False,True]:
  t=version(85,'Long' if boss else 'C')
  get(t,'Flameblast')[0].set('skillStageCount','8');save(t,'Eight'+str(boss),2,True)
 for l in (85,95):
  for k,t in [('A',tree('Map'+str(l))),('C',version(l))]:
   for mode,res in [('white',0),('rare',30),('deep',60)]:
    u=cp(t);config(u,enemyIsBoss='None',enemyChaosResist=res,conditionEnemyRareOrUnique=mode!='white');save(u,'mob'+k+str(l)+mode)
if __name__=='__main__':variant()
