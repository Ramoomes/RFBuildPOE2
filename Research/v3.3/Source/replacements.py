"""Deterministic staged controls; preserve the input baseline and all provenance boundaries."""
from pathlib import Path
import argparse,copy,hashlib,json,re,sys,xml.etree.ElementTree as ET,zipfile
J=(19,20,22,23,24,30,31)
NODEIDS={30:'23960',31:'39087'}
def item(x,i):return x.find('Items/Item[@id="%s"]'%i)
def load(p):return ET.fromstring(Path(p).read_bytes())
def rep(x,i,a,b):
 it=item(x,i);assert it is not None and it.text.count(a)==1,(i,a);it.text=it.text.replace(a,b)
def replace_items(x,base,i,slot=None):
 dst=item(x,i); src=item(base,i) if slot is None else item(base,base.find('Items/ItemSet/Slot[@name="%s"]'%slot).get('itemId'))
 assert dst is not None and src is not None, (i,slot);dst.text=src.text
def replace_five(x,w,key):
 i=5
 if key=='five':
  rep(x,i,'Sockets: S S S S S S','Sockets: S S S S S');rep(x,i,'Rune: Greater Desert Rune\nLevelReq:','LevelReq:');rep(x,i,'192%','160%');rep(x,i,'360%','300%');return
 if key=='plain5':
  t=item(x,i).text
  t=t.replace('Runemastered Runic Fork','Runic Fork').replace('FourWandUnique2VerisiumUnique3','FourWandUnique2')
  t=t.replace('{tags:runic_ward}+300 to maximum Runic Ward\n','').replace('Implicits: 4','Implicits: 3')
  item(x,i).text=t;return
 if key=='have':replace_items(x,w,i);return
 raise ValueError(key)
def voice(x,n):
 ins=x.find('Tree/Spec/Sockets')
 t=x.find('Tree/Spec')
 allchild=[(q.get('nodeId'),q.get('itemId')) for q in list(ins) if q.get('itemId') in {'23','24','30','31'}] # checked by canonical below
 # Exact source adjacency is validated by explicit previously audited 2V nodes.
 allchild=[(q.get('nodeId'),int(q.get('itemId'))) for q in list(ins) if q.get('nodeId') in {'23960','39087','62152','26178'}]
 assert len(allchild)==4
 if n==2:
  assert NODEIDS=={i:node for node,i in allchild if i in (30,31)}
  for i,node in NODEIDS.items():ins.remove(ins.find('Socket[@nodeId="%s"]'%node));x.find('Items').remove(item(x,i))
  rep(x,21,'Allocates 4 Sinister Jewel sockets','Allocates 2 Sinister Jewel sockets')
 elif n==0:
  for node,i in allchild:ins.remove(ins.find('Socket[@nodeId="%s"]'%node));x.find('Items').remove(item(x,i))
  rare(x,21,'sustain')
 else:raise ValueError(n)
def ids(x):
 return [int(q.get('id')) for q in x.findall('Items/Item')]
ELE='{prefix}{tags:elemental_damage,damage,elemental,fire,cold,lightning}12% increased Elemental Damage'
MAG='{prefix}{tags:damage,ailment}12% increased Magnitude of Ailments you inflict'
SUS='{suffix}{tags:resource,life}9% increased Life Regeneration rate'
FIRE='{suffix}{tags:elemental_resistance,fire_resistance,elemental,fire,resistance}+1% to Maximum Fire Resistance'
FASTER='{suffix}{tags:damage,ailment}Damaging Ailments deal damage 6% faster'
AOF='{prefix}6% increased Area of Effect'
def rare(x,i,kind,res=None):
 t=['','Rarity: RARE','Ordinary four-affix '+kind]
 if kind=='sustain':t+=['Ruby',ELE,AOF,FIRE,SUS]
 elif kind=='clear':t+=['Sapphire',ELE,AOF,FASTER]
 elif kind=='speed':t+=['Emerald',ELE,MAG,FASTER]
 else:raise ValueError(kind)
 if res:
  t[3:3]=['Item Level: 84','Implicits: 1',res];t+=['Corrupted']
 else:t[3:3]=['Item Level: 84','Implicits: 0']
 item(x,i).text='\n'.join(t)+'\n'
def nats(x,keep_corrupt=False):
 for i in J:
  q=item(x,i)
  if q is None:continue
  res=next((l for l in q.text.splitlines() if l.startswith('{corrupted}')),None)
  rare(x,i,'speed',res if keep_corrupt else None)
def cloak(x,percent):
 t=item(x,1).text
 t=t.replace('60% of Physical Damage taken as Fire Damage',str(percent)+'% of Physical Damage taken as Fire Damage').replace('Implicits: 4','Implicits: 3').replace('{corrupted}5% additional Physical Damage Reduction\n','').replace('Twice Corrupted\n','')
 if percent==50:
  lines=t.splitlines()
  for idx,ln in enumerate(lines):
   if ln=='Sockets: S S':lines[idx]='Sockets: S'
  t='\n'.join(lines)+'\n'
  t=t.replace('Rune: Atziri\'s Soul Core of Vitality\n','').replace('{enchant}{rune}1% increased Maximum Life for each Corrupted Item Equipped\n','').replace('{enchant}{rune}Corrupting will always result in change\n','').replace('Implicits: 3','Implicits: 1')
 item(x,1).text=t
def amu(x,l):
 assert l in (2,4)
 rep(x,6,'+6 to Level of all Fire Skills','+'+str(l)+' to Level of all Fire Skills')
 rep(x,6,'Take 102 Fire Damage','Take 100 Fire Damage')
 rep(x,6,'\nCorrupted\n','\n')
def glove(x):
 rep(x,3,'Rune: Katla\'s Gloom\n','')
 rep(x,3,'Sockets: S S','Sockets: S')
 rep(x,3,'{enchant}{rune}+144 to maximum Life','{enchant}{rune}+90 to maximum Life')
 rep(x,3,'{enchant}{rune}Bonded: 40% reduced Effect of Non-Damaging Ailments on you\n{enchant}{rune}Can roll Decay modifiers\n','')
 rep(x,3,'{crafted}60% increased effect of Socketed Augment Items\n','')
 rep(x,3,'Implicits: 3','Implicits: 1')
 rep(x,3,'\nCorrupted\n','\n')
 # Ordinary natural mod pools: retain only identified existing life, ignite and ailment rolls (suffix family).
 rep(x,3,'27% increased Curse Magnitudes\n','')
 rep(x,3,'{suffix}30% increased Duration of Damaging Ailments on Enemies\n','')
 # Legal exact suffix group tested separately; ordinary fixture has free places.
def support_route(x,k):
 m={'area':((53294,39594),(17517,13233)),'hard':((53294,39594,51248),(56910,14926,50609)),'life':((53294,39594,51248),(21716,9583,47316)),'recovery':((53294,39594,51248),(30704,22045,13505))}
 old,new=m[k];sp=x.find('Tree/Spec');cur=set(map(int,sp.get('nodes').split(',')));assert set(old)<=cur and not set(new)&cur
 sp.set('nodes',','.join(map(str,sorted(cur-set(old)|set(new)))))
def bankring(x):
 # Synthetic conventional body/armour/attribute resistance controls only; these are not witnessed donors.
 rep(x,8,'{corrupted}{tags:damage}60% increased Damage\n','');rep(x,8,'Implicits: 2','Implicits: 1');rep(x,8,'\nCorrupted\n','\n')
def ringchaos(x):
 rep(x,8,'+27% to Chaos Resistance','+35% to Chaos Resistance')
def bodyswap(x,p):
 replace_items(x,p,1,'Body Armour')
def bodyplain(x):cloak(x,50)
def capbank(x,k):
 source='{suffix}{tags:attribute}+33 to Strength'
 if k=='cold':
  to='{suffix}{tags:cold,cold_resistance,elemental,elemental_resistance,resistance}+39% to Cold Resistance'
 elif k=='light':
  to='{suffix}{tags:lightning,lightning_resistance,elemental,elemental_resistance,resistance}+39% to Lightning Resistance'
 else:raise ValueError(k)
 rep(x,13,source,to)
def write(x,id,o,provenance):
 for a in ['Tree/Spec','Skills/SkillSet','Items/ItemSet','Config/ConfigSet']:x.find(a).set('title',id)
 x.find('Notes').text=f'Исследовательский контроль {id}. MODEL ≠ игра. Полная цена и торговый лот не подтверждены. Сверь таблицу и защитные пороги; не заменяй рабочий комплект.'
 b=ET.tostring(x,encoding='utf-8',xml_declaration=True)
 (o/f'{id}.xml').write_bytes(b);return dict(id=id,sha256=hashlib.sha256(b).hexdigest(),ops=provenance)
def main():
 a=argparse.ArgumentParser();a.add_argument('--mp',required=True,type=Path,help='v3.2 architecture Finalists/PoB');a.add_argument('--v31',required=True,type=Path,help='v3.1 ZIP');a.add_argument('--out',required=True,type=Path);a=a.parse_args();a.out.mkdir(parents=True,exist_ok=True)
 s=load(a.mp/'MP_S_M7.xml')
 with zipfile.ZipFile(a.v31) as z:
  w=ET.fromstring(z.read('Presets/v3.1/RF31_Protected_708_Witness.xml')); h=ET.fromstring(z.read('Presets/v3.1/BR31_H117_R5Greater_Int.xml'));d=ET.fromstring(z.read('Presets/v3.1/BR31_Donor_Lesser.xml'))
 layouts=[]
 def f(key,*ops):
  x=copy.deepcopy(s);p=[]
  for op,*params in ops:p.append([op.__name__,*[i for i in params if not isinstance(i,ET.Element)]]);op(x,*params)
  layouts.append(write(x,key,a.out,p))
 v0=(voice,0);v2=(voice,2);ww=(replace_five,w,'have');f5=(replace_five,w,'five');p5=(replace_five,w,'plain5');nat=(nats,False);nc=(nats,True);am=(amu,4);cl=(cloak,50);r0=(bankring,);gg=(glove,);cc=(capbank,'cold');ll=(capbank,'light');ch=(ringchaos,); hard=(support_route,'hard'); life=(support_route,'life');rw=(support_route,'recovery')
 o0=(rare,15,'sustain');o1=(rare,16,'sustain');o2=(rare,17,'sustain');o3=(rare,18,'sustain')
 f('V33_B0')
 f('V33_B_2V',v2)
 f('V33_B_NoV',v0)
 f('V33_B_6G',ww)
 f('V33_B_5G',ww,f5)
 f('V33_B_Plain5G',ww,f5,p5)
 f('V33_B_Natural',nat)
 f('V33_B_NaturalC',nc)
 f('V33_B_Cloak50',cl)
 f('V33_B_F4',am)
 f('V33_B_GlovePlain',gg)
 f('V33_B_RingPlain',r0)
 for suffix,ope in [('Heart',o0),('Mega',o1),('Dark',o2),('Pale',o3)]:
  f('V33_R_'+suffix,ope)
 f('V33_2V6G_M7',ww,v2)
 f('V33_0V6G_M7',ww,v0)
 for k,oper in [('2V6G',[ww,v2]),('0V6G',[ww,v0]),('0V5G',[ww,f5,p5,v0])]:
  f('V33_'+k+'_NaturalC',*oper,nc)
  f('V33_'+k+'_Natural',*oper,nat)
  f('V33_'+k+'_NaturalCold',*oper,nat,cc,ch)
  f('V33_'+k+'_F4NaturalCold',*oper,nat,am,cc,ch)
  f('V33_'+k+'_F4GloveRing',*oper,nat,am,cc,ch,gg,r0)
 f('V33_0V6G_AllNatural',ww,v0,nat,am,cc,ch,r0,gg,cl,o0,o1,o2,o3)
 f('V33_0V5G_AllNatural',ww,f5,p5,v0,nat,am,cc,ch,r0,gg,cl,o0,o1,o2,o3)
 f('V33_0V6G_AllNatural_Life',ww,v0,nat,am,cc,ch,r0,gg,cl,o0,o1,o2,o3,life)
 f('V33_0V5G_AllNatural_White',ww,f5,p5,v0,nat,am,cc,ch,r0,gg,(bodyswap,h),o0,o1,o2,o3,hard)
 (a.out/'manifest.json').write_text(json.dumps(layouts,indent=2))
if __name__=='__main__':main()
