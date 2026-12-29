from build import *
O='Overwhelming Presence';W='Withering Presence';B='Blasphemy'
def aura(t,code):
 o=skill(t,O);w=skill(t,W);b=skill(t,B)
 for a in [o,w,b]:a.set('enabled','true')
 o[:]=o[:1]
 for k in code.split():
  if k in ['-O','-W','-B']:{'-O':o,'-W':w,'-B':b}[k].set('enabled','false')
  elif k=='T':group(t,'Time of Need',16,'Cooldown Recovery II')
  elif k=='A':group(t,"Alchemist's Boon",14)
  elif k=='D':group(t,'Wind Dancer',4)
  elif k=='G':group(t,'Ghost Dance',4)
  elif k=='M':group(t,'Mana Remnants',14)
  elif k=='DD':b.append(gem("Dialla's Desire"))
  elif k=='EFF':b.append(gem('Efficiency II'))
  elif k=='P':b.append(gem('Heightened Curse'))
  elif k[0] in 'VCQLH':o.append(gem(dict(V='Vitality',C='Cannibalism',Q='Clarity',L='Precision',H='Herbalism')[k[0]]+' '+'I'*int(k[1])))
  elif k.startswith('b'):b[0].set('level',k[1:])
  elif k.startswith('o'):o[0].set('level',k[1:])
  elif k.startswith('w'):w[0].set('level',k[1:])
  elif k.startswith('d'):b[1].set('level',k[1:])
 return t
if __name__=='__main__':
 for c in ['-W','-O','-B','-W C1','-W V1','-W V2','C1','','V1','V2','C2','C1 V1','C1 V2','T','C1 T','C1 T V1','C1 T V2','C2 T V2','Q1','Q2','H1','H2','D','A','G','M','DD','EFF','b17','b18','d16','d17','o17','o18','o19','o20','w17','w18','w19','w20','C2 T V2 Q2','C1 T V2 Q1 H1']:
  t=aura(setup(ref85()),c);save(t,'a_'+c.replace(' ','_'))
 for i in [1,2,5,10]:
  t=setup(ref85());config(t,multiplierWitheredStackCount=i);save(t,'a_stacks'+str(i))
 for m in ['None','Boss','Pinnacle']:
  for resist in [0,30,60]:
   t=setup(ref85());config(t,enemyIsBoss=m,enemyChaosResist=resist);save(t,'mob_'+m+str(resist))
 for j in [1,4]:
  for name in ["Dialla's Desire","Xoph's Pyre","Fire Attunement","Scouring Flame","Swift Affliction I","Vorana's Siege",'Wildfire']:
   t=setup(xml('Best86'),rad='std');s=skill(t,'Radiance');s[2 if name=='Scouring Flame'else 5 if name=='Swift Affliction I'else j]=gem(name);save(t,'lin_'+name.split()[0].replace("'","")+str(j))
