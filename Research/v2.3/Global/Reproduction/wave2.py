from search23 import *
def jewel(x,id,imp):
 it=item(x,id); ls=it.text.strip().splitlines(); j=ls.index('Implicits: 0');ls[j:j+1]=['Implicits: 1','{corrupted}'+imp];it.text='\n'+'\n'.join(ls+['Corrupted'])+'\n'
def fixproc(x,h): # recombine, not edit owned items after corruption
 if h=='none':return
 it=item(x,13)
 if 'Sunsplinter' in it.text:
  nt={'onecrit':(["Soul Core of Atmohua","Soul Core of Ticaba"],["Convert 40% of Requirements to Strength","Hits against you have 50% reduced Critical Damage Bonus"]),'dual':(["Perfect Body Rune","Perfect Body Rune"],["+180 to maximum Life"]),'critlife':(["Perfect Body Rune","Soul Core of Ticaba"],["+90 to maximum Life","Hits against you have 50% reduced Critical Damage Bonus"]),'critox':(["Ox Idol","Soul Core of Ticaba"],["15% increased Block chance","Hits against you have 50% reduced Critical Damage Bonus"])}
  raw=it.text;rs,mods=nt[h];raw=raw.replace('Rune: Soul Core of Atmohua\nRune: Soul Core of Atmohua','\n'.join('Rune: '+v for v in rs)).replace('Implicits: 2','Implicits: '+str(1+len(mods))).replace('{enchant}{rune}Convert 80% of Requirements to Strength','\n'.join('{enchant}{rune}'+v for v in mods));it.text=raw
  if h!='onecrit':jewel(x,19,'+6 to Dexterity')
def refund(x):
 # remove damage trades from Y and restore its original 3 regen/Fire nodes.
 s=x.find('Tree/Spec');nd=set(s.get('nodes').split(','));m={str(z) for z in [61977,61471,49153]}
 if not nd.issuperset(m):return
 nd-=m;nd.update(map(str,[50609,14926,33397]));s.set('nodes',','.join(sorted(nd,key=int)))
def improve(x,how):
 if how=='none':return
 be=item(x,7);be.text=be.text.replace('{tags:life,resource}+175 to maximum Life','{tags:mana,resource}+124 to maximum Mana\n{tags:life,resource}+175 to maximum Life')
 if how in ['regen','dualregen']:
  it=item(x,2);it.text=it.text.replace('{tags:elemental,elemental_resistance,lightning,lightning_resistance,resistance}+37% to Lightning Resistance','{tags:life,resource}23 Life Regeneration per second')
  for id in [20,22,23,24]:
   if item(x,id) is not None:jewel(x,id,'+10% to Lightning Resistance')
 if how=='dualregen':
  be.text=be.text.replace('{tags:chaos,chaos_resistance,resistance}+27% to Chaos Resistance','{tags:life,resource}29 Life Regeneration per second')
  for id in [30,31]:
   if item(x,id) is not None:jewel(x,id,'+7% to Chaos Resistance')
def tab(x,n=6):
 it=item(x,1);it.text='\nRarity: UNIQUE\nTabula Rasa\nGarment\nSockets: J J J J J J\nImplicits: 0\n'
 for i in range(n):
  k=50+i;j=E.SubElement(x.find('Items'),'Item',id=str(k));j.text=item(x,22).text
  # use defensive Fire corruption implicit on each (base gear loses Cloak's +47 Fire and the Coal Stoker share);
  if 'Implicits: 1' in j.text:j.text=j.text.replace('Implicits: 1','Implicits: 0');j.text='\n'.join(l for l in j.text.splitlines() if not ('{corrupted}' in l or l.strip()=='Corrupted'))
  jewel(x,k,'+9% to Fire Resistance')
  E.SubElement(x.find('Items/ItemSet'),'Slot',name='Body Armour Jewel Socket '+str(i+1),itemId=str(k))
def adorned(x):
 it=item(x,20);it.text='\nRarity: UNIQUE\nThe Adorned\nDiamond\nLimited to: 1\nImplicits: 0\n29% increased Effect of Jewel Socket Passive Skills\ncontaining Corrupted Rare Jewels\nCorrupted\n'
 for k in [19,22,23,24,30,31]:
  if item(x,k) is not None and 'Corrupted' not in item(x,k).text:jewel(x,k,'+6 to Strength')
def perfect(x):
 it=item(x,5);it.text=it.text.replace('Greater Desert Rune','Perfect Desert Rune').replace('192% of Damage as Extra Fire Damage','216% of Damage as Extra Fire Damage').replace('360% increased Ignite Magnitude','480% increased Ignite Magnitude');it.text='\n'.join(l for l in it.text.splitlines() if not l.startswith('Unique ID:'))+'\n'
def snapshot(b,sup,typ,sh,repair='regen',tree='base',ad=False,wp='Greater'):
 x=assemble(b,sup,body='wolf+eye',heAlloc='baseline',shield='tower' if sh=='tower' else 'base')
 if typ=='tab':tab(x)
 fixproc(x,'none' if sh=='tower' else sh);improve(x,repair)
 if tree=='regen':refund(x)
 if ad:adorned(x)
 if wp=='Perfect':perfect(x)
 return x
for (b,sup,typ,sh) in itertools.product(['Y005','N0002'],['long','wide','compact'],['cloak','tab'],['dual','critlife','tower']):
 if b=='N0002' and sh!='tower':continue
 for repair,tree,ad in [('regen','base',False),('regen','regen',False),('dualregen','base',True)]:
  d=dict(b=b,sup=sup,typ=typ,sh=sh,repair=repair,tree=tree,ad=ad);add(snapshot(**d),d,'R')
for b,sup,typ,sh in itertools.product(['Y017','Y005'],['long','compact','wide'],['tab'],['dual']):
 d=dict(b=b,sup=sup,typ=typ,sh=sh,ad=True,wp='Perfect');add(snapshot(**d),d,'R')
(P/'manifest2.json').write_text(json.dumps(exp,indent=1));print(len(exp))
