from aura import *
def tuned(t,code='C2',rad='pace',fb='Fast'):
 t=aura(setup(t,fb,rad),code+' b17 d17 w17 o19')
 return t
def weapon(t,w,rabbit=False):
 if w=='Ash':return t
 for name in ['Burning Effigy','Spirit of Ngamahu']:skills(t).remove(skill(t,name))
 a=t.find('.//Item[@id="13"]')
 a[:]=[]
 if w=='Sac':
  a.text=xml('Sac99').find('.//Item[@id="13"]').text;skills(t).append(cp(skill(xml('Sac99'),'Purity of Fire')))
 else:
  a.text="""
Rarity: UNIQUE
Palm of the Dreamer
Shrine Sceptre
Spirit: 0
Quality: 0
LevelReq: 65
Implicits: 1
Grants Skill: Level 18 Impurity
100% reduced Spirit
Gain 27% of Damage as Extra Chaos Damage
Allies in your Presence deal 13 to 25 added Attack Chaos Damage
+10 to all Attributes
23% reduced Light Radius
1% reduced Skill Effect Duration
Grants effect of Dreaming Gloom Shrine
"""
  s=group(t,'Impurity',18);s.set('source','Item:13:Palm of the Dreamer, Shrine Sceptre');s.set('slot','Weapon 1')
 if rabbit:
  a.text=a.text.replace('Implicits: 1','Sockets: S\nRune: Rabbit Idol\nImplicits: 2\n{enchant}{rune}15% increased Spirit')
 return t
if __name__=='__main__':
 for c in ['C2','T','V1','C1 Q1','V2','C1 V2','C1 P','C1 DD V1','DD V2','P','C1 T V2','C1 V1','C2 V2','C1 -W V2','C1 -W','C1 V2 T Q1','C2 V2 T Q2 H2','C2 V2 T Q2 H2 P']:
  t=tuned(ref85(),c);save(t,'t_'+c.replace(' ','_'))
 for w in ['Ash','Palm','Sac']:
  for rabbit in ([False,True] if w!='Ash' else [False]):
   t=weapon(tuned(ref85()),w,rabbit)
   for m in ['','_FB']:save(t,'wep_'+w+str(int(rabbit))+m,bool(m))
 for i in [16,17,18,19,20]:
  t=tuned(ref85(),'T');skill(t,'Time of Need')[0].set('level',str(i));save(t,'ton_'+str(i))
 for k in ['None','Boss','Pinnacle']:
  for w in ['Ash','Palm','Sac']:
   t=weapon(tuned(ref85()),w);config(t,enemyIsBoss=k)
   save(t,'enc_'+w+k);save(t,'enc_'+w+k+'_FB',True)
