from search23 import *
exec((P/'wave2.py').read_text().split('for (b,sup,typ,sh)')[0])
def bootES(x,mode):
 if mode=='same':return
 it=item(x,2);z=it.text;z=z.replace('Vaal Greaves','Sekhema Sandals')
 if mode=='lifeES':z=z.replace('98% increased Armour','100% increased Energy Shield')
 if mode=='fullES':z=z.replace('{tags:life,resource}+155 to maximum Life','{tags:defences,energy_shield}+60 to maximum Energy Shield').replace('98% increased Armour','100% increased Energy Shield')
 it.text=z
def gloveES(x):
 it=item(x,3)
 it.text="""
Rarity: RARE
Ward Weaver
Sirenscale Gloves
Item Level: 84
Quality: 20
Sockets: S S
Rune: Soul Core of Puhuarte
Rune: Perfect Body Rune
Implicits: 2
{enchant}{rune}+2% to Maximum Fire Resistance
{enchant}{rune}+90 to maximum Life
{tags:defences,energy_shield}+60 to maximum Energy Shield
{tags:defences,energy_shield}100% increased Energy Shield
{tags:life,resource}+145 to maximum Life
{tags:chaos,resistance}+27% to Chaos Resistance
{tags:fire,resistance}+45% to Fire Resistance
{tags:attribute}+33 to Intelligence
Corrupted
"""
 o=x.find('Tree/Spec/Overrides/AttributeOverride');ns=set(x.find('Tree/Spec').get('nodes').split(','));ins=o.get('intNodes').split(',');st=o.get('strNodes').split(',')
 for n in [z for z in ins if z in ns][:6]:
  ins.remove(n);st.append(n)
 o.set('intNodes',','.join(ins));o.set('strNodes',','.join(st))
 # Limited to 1 Puhuarte total; taken off previous gloves, never duplicated.
def modifyJewels(x,k,kind):
 for i in [22,23,24,20,30,31,19][:k]:
  it=item(x,i)
  if it is None:continue
  t=it.text
  if 'Emerald' not in t and 'Sapphire' not in t:continue
  name,imp='Ward shell',next((l for l in t.splitlines() if l.startswith('{corrupted}')),None)
  it.text='\nRarity: RARE\n'+name+'\nSapphire\nImplicits: '+str(int(bool(imp)))+'\n'+((imp+'\n') if imp else '')+'18% increased maximum Energy Shield\n12% increased Magnitude of Ailments you inflict\n9% increased Duration of Damaging Ailments on Enemies\n'+('6% of Damage is taken from Mana before Life' if i==22 or kind=='mana' else 'Damaging Ailments deal damage 6% faster')+('\nCorrupted' if imp else '')+'\n'
def bellt(x,mode):
 it=item(x,7)
 if mode=='regen':it.text=it.text.replace('{tags:chaos,chaos_resistance,resistance}+27% to Chaos Resistance','{tags:life,resource}29 Life Regeneration per second')
 if mode=='phys':
  it.text=it.text.replace('{tags:mana,resource}+124 to maximum Mana','{tags:mana,resource}+124 to maximum Mana')
def towerbase(x):
 it=item(x,13)
 if 'Blacksteel Tower Shield' in it.text:it.text=it.text.replace('Blacksteel Tower Shield','Vaal Tower Shield')
def adopt(x,k,kind):modifyJewels(x,k,kind)
def ringdef(x,mode):
 if mode=='original':return
 it=item(x,8)
 if '60% increased Damage' in it.text:
  if '45% to Fire Resistance' in it.text and mode=='fireloss':
   # Same Kamasa sacrifice, but retire natural Fire suffix in lieu of Life. Fire loss can demote level/affinity.
   it.text=it.text.replace('{tags:fire}+45% to Fire Resistance','{tags:life,resource}+125 to maximum Life')
  elif mode=='30life':
   it.text=it.text.replace('60% increased Damage','30% increased Damage').replace('{tags:fire}40% increased Fire Damage','{tags:life,resource}+125 to maximum Life\n{tags:fire}40% increased Fire Damage')
 if mode=='biglife':it.text=it.text.replace('+125 to maximum Life','+139 to maximum Life')
def new(base,heA,boot,gl,ns,ring='original',typ='cloak',sup='long'):
 x=snapshot(base,sup,typ,'tower' if base in ('N0002','Y005tower') else 'dual') if base!='Y005tower' else snapshot('Y005',sup,typ,'tower')
 he(x,heA);bootES(x,boot); 
 if gl:gloveES(x);bellt(x,'regen')
 towerbase(x);adopt(x,ns,'normal');ringdef(x,ring)
 if gl: # regain the lost +1 all max from reduced Puhuarte effect; change previously Emerald rare to real Ruby
  it=item(x,19);old=next((l for l in it.text.splitlines() if l.startswith('{corrupted}')),None)
  it.text='\nRarity: RARE\nPhoenix Guard\nRuby\nImplicits: '+str(int(bool(old)))+'\n'+((old+'\n')if old else '')+'12% increased Ignite Magnitude\n12% increased Fire Damage\n+1% to Maximum Fire Resistance\n9% increased Life Regeneration rate\n'+('Corrupted\n' if old else '')
 return x
for base,heA,gl,ns in itertools.product(['N0002','Y005','Y005tower'],['Catalysis','Vampiric Transfusion'],[False,True],[0,2,4]):
 d=dict(base=base,heA=heA,boot='fullES',gl=gl,ns=ns,ring='30life');add(new(**d),d,'S')
for base,sh,nr in itertools.product(['Y005','N0002'],['Catalysis','Vampiric Transfusion'],['fireloss','biglife','original']):
 for gl in [False,True]:
  d=dict(base=base,heA=sh,boot='lifeES',gl=gl,ns=2,ring=nr);add(new(**d),d,'S')
for base,ns,sup in itertools.product(['Y005','N0002'],[0,2,4],['long','compact']):
 d=dict(base=base,heA='Catalysis',boot='fullES',gl=False,ns=ns,ring='30life',typ='tab',sup=sup);add(new(**d),d,'S')
(P/'manifest3.json').write_text(json.dumps(exp,indent=1));print(len(exp))
