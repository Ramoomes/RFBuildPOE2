from pathlib import Path as P
import xml.etree.ElementTree as E,itertools,copy,hashlib,json,re,csv,sys
w=P(__file__).resolve().parent;root=w.parent;pr=root/'prior'
src=pr/'Research/v2.1/Optimizer/Finalists/E0027.xml'
donor={}
def getit(x,id):return x.find(f"Items/Item[@id='{id}']")
def other(k,slot):
 if k not in donor:donor[k]=E.parse(next((pr/'Competitors').rglob(k+'.xml'))).getroot()
 x=donor[k];s=x.find(f"Items/ItemSet/Slot[@name='{slot}']");return getit(x,s.get('itemId')).text
def decl(x,n):return x.find(f"Skills/SkillSet/Skill/Gem[@nameSpec='{n}']")
def swapgem(x,old,new):
 a=decl(x,old); d=None
 for p in [pr/'Research/v2.1/Mechanics/Inputs/AuraMax_compact.xml',pr/'Research/v2.0/Replay_Selected/D009-Full.xml',pr/'Research/v2.1/Optimizer/Finalists/A0000.xml']:
  if p.exists():
   e=E.parse(p).getroot();q=decl(e,new)
   if q is not None:d=q;break
 if d is None:raise RuntimeError(new)
 a.attrib.clear();a.attrib.update(d.attrib)
def adjust_attr(x,dx=0,ii=0):
 o=x.find('Tree/Spec/Overrides/AttributeOverride');nd=set(x.find('Tree/Spec').get('nodes').split(',')); keys=['strNodes','dexNodes','intNodes'];ss=[o.get(k).split(',') for k in keys]
 for i,n in [(1,dx),(2,ii)]:
  for el in [el for el in ss[0] if el in nd][:n]:
   ss[0].remove(el);ss[i].append(el)
 for k,v in zip(keys,ss):o.set(k,','.join(v))
def asc(x,old,new):
 s=x.find('Tree/Spec');nd=set(s.get('nodes').split(','));nd.difference_update(map(str,old));nd.update(map(str,new));s.set('nodes',','.join(sorted(nd,key=int)))
def newring(typ):
 # All natural mods matched audited /0.27.0 database. Light and mana regeneration are a single suffix. Total six lines can exceed affix count.
 allres='+16% to all Elemental Resistances';fire='+45% to Fire Resistance';cold='+45% to Cold Resistance';lig='+45% to Lightning Resistance';cha='+27% to Chaos Resistance';dex='+33 to Dexterity';light='15% increased Light Radius\n22% increased Mana Regeneration Rate'
 if typ=='keep':return None
 if typ=='real':return other('Runeseeker-Ganja','Ring 2')
 if typ=='prism':base='Prismatic Ring';imp=['+10% to all Elemental Resistances'];mods=['+125 to maximum Life','40% increased Fire Damage',allres,cha,light]
 if typ in ['gloam','gloamd','gloaml','gloamcold','gloamlit']:
  base='Gloam Ring';imp=['-1 Prefix Modifier allowed','+1 Suffix Modifier allowed'];mods=['+125 to maximum Life','40% increased Fire Damage',allres,cha,{'gloam':fire,'gloamd':dex,'gloaml':light,'gloamcold':cold,'gloamlit':lig}[typ],light if typ!='gloaml' else fire]
 if typ=='ten':base='Tenebrous Ring';imp=['-2 Prefix Modifiers allowed','+2 Suffix Modifiers allowed'];mods=['40% increased Fire Damage',fire,allres,cha,light,dex]
 return '\n'+'\n'.join(['Rarity: RARE','Modeled resistance bank '+typ,base,'Item Level: 82','Implicits: '+str(len(imp))]+imp+mods)+'\n'
def glove(n):
 if n=='keep':return None
 k={'MEK':'MEK_ZeroButton','Mcap':'MEK_ZeroButton','Mwith':'MEK_ZeroButton','Ploy':'MsPloy','Ganja':'Runeseeker-Ganja','Kall':'KallGriefedHimself-Live'}
 v=other(k[n],'Gloves')
 if n in ['Mcap','Mwith']:
  v=re.sub('^Unique ID:.*\n','',v,flags=re.M)
  v=v.replace("Courtesan Mannan's Rune of Cruelty","Soul Core of Puhuarte" if n=='Mcap' else "Fenumus' Rune of Draining")
  v=v.replace('{enchant}{rune}Bonded: 24% increased Duration of Damaging Ailments on Enemies\n','')
  v=v.replace('Implicits: 4','Implicits: 3').replace('{enchant}{rune}32% increased Magnitude of Damaging Ailments you inflict','{enchant}{rune}+3% to Maximum Fire Resistance' if n=='Mcap' else '{enchant}{rune}32% increased Withered Magnitude')
 return v
def runecolored(v,n,inp=1): # for previously unbound unlocked base socket
 return v
def make(params):
 x=E.parse(src).getroot(); g,r,sh,body,cap,rs,sup,dx,wp=params
 it=lambda n:getit(x,n)
 if g!='keep':it(3).text=glove(g)
 if r!='keep':it(8).text=newring(r)
 if sh not in ['keep','freefire','serle']:it(13).text=other('Runeseeker-Ganja','Weapon 2')
 if sh=='sun2':
  v=it(13).text;v=re.sub('^Unique ID:.*\n','',v,flags=re.M)
  it(13).text=v.replace('Rune: Soul Core of Zantipi','Rune: Soul Core of Atmohua').replace('Rune: Soul Core of Ticaba','Rune: Soul Core of Atmohua').replace('Implicits: 3','Implicits: 2').replace('{enchant}{rune}Hits against you have 50% reduced Critical Damage Bonus\n','').replace('Convert 40% of Requirements to Intelligence','Convert 80% of Requirements to Strength')
 if sh in ['freefire','serle']:
  v=it(13).text
  if sh=='freefire':v=v.replace('Corrupted','+45% to Fire Resistance\nCorrupted')
  else: # use 3rd ordinary original suffix, not a free seventh affix
   v=v.replace('Corrupted','+45% to Cold Resistance\nCorrupted')
  it(13).text=v
 if body in ['cloak','morior','morK']:
  it(1).text=other({'cloak':'Runeseeker-Ganja','morior':'MEK_ZeroButton','morK':'KallGriefedHimself-Live'}[body],'Body Armour');asc(x,[9988,61039,9997,60913,13772],[5386,22541,20895,47184])
 if body=='crit':asc(x,[13772],[110])
 if body=='noTa':asc(x,[61039],[110])
 if cap:
  for id in [19,20,24,23,22][:cap]:
   it(id).text='\nRarity: RARE\nPhoenix Test\nRuby\nImplicits: 0\n12% increased Fire Damage\n12% increased Ignite Magnitude\n+1% to Maximum Fire Resistance\n9% increased Life Regeneration rate\n'
 if rs in ['fire','cold','lightning','chaos']:
  v=it(2).text
  if rs=='chaos':
   v=v.replace('Rune: Perfect Body Rune','Rune: Soul Core of Tacati',1).replace('Implicits: 1','Implicits: 2').replace('+180 to maximum Life','+90 to maximum Life\n{enchant}{rune}+13% to Chaos Resistance')
  else:
   nm={'fire':'Desert','cold':'Glacial','lightning':'Storm'}[rs];v=v.replace('Rune: Perfect Body Rune','Rune: Perfect '+nm+' Rune',1).replace('Implicits: 1','Implicits: 2').replace('+180 to maximum Life','+90 to maximum Life\n{enchant}{rune}+22% to '+rs.title()+' Resistance')
  it(2).text=v
 if sup in ['short','mid']:swapgem(x,'Eternal Flame II','Concentrated Area' if sup=='short' else 'Ignite III')
 if sup=='compact':swapgem(x,'Magnified Area II','Concentrated Area')
 if dx:adjust_attr(x,dx)
 if wp:
  s=x.find("Skills/SkillSet/Skill[Gem[@nameSpec='Withering Presence']]") if False else next(s for s in x.findall('Skills/SkillSet/Skill') if s.find("Gem[@nameSpec='Withering Presence']") is not None);s.set('enabled','true');s[0].set('level',str(wp))
 return x
cases=[];seen={}
def add(*q):
 try:x=make(q)
 except Exception as e: print('ERR',q,e);raise
 d=E.tostring(x);key=hashlib.sha256(d).hexdigest()
 if key in seen:return
 code='J%04d'%len(cases);seen[key]=code;cases.append(dict(id=code,glove=q[0],ring=q[1],shield=q[2],body=q[3],capRubies=q[4],bootRune=q[5],supports=q[6],dx=q[7],wp=q[8],sha=key));(w/'xml'/(code+'.xml')).write_bytes(d)
def base(**kw):d=dict(glove='keep',ring='keep',shield='keep',body='keep',capRubies=0,bootRune='keep',supports='wide',dx=0,wp=0);d.update(kw);add(*d.values())
if __name__=='__main__':
 base()
 for g,r,sh,body in itertools.product(['keep','Mcap','MEK','Ploy','Ganja','Kall'],['keep','gloam','gloamd','ten','prism'],['keep','sun2'],['keep']):
  base(glove=g,ring=r,shield=sh,dx=(3 if 'sun' in sh and r!='ten' and r!='gloamd' else 0))
 for body,r,g in itertools.product(['crit','noTa','cloak','morior','morK'],['gloam','ten'],['Mcap','Ploy']):base(glove=g,ring=r,body=body,shield='freefire',dx=4)
 for g,cap,sh in itertools.product(['MEK','Mcap','keep'],[0,1,2,3],['freefire','sun2']):base(glove=g,capRubies=cap,shield=sh,ring='gloamd',wp=13)
 for r,sh,g in itertools.product(['gloamcold','gloamlit','real'],['freefire','sun2'],['Mcap','MEK']):base(glove=g,ring=r,shield=sh,wp=13,dx=4)
 for g,su in itertools.product(['Mcap','MEK','keep'],['short','compact','mid']):base(glove=g,ring='gloamd',shield='sun2',supports=su,wp=13)
 for g,su in itertools.product(['Mcap','Mwith','MEK'],['wide','short','compact']):base(glove=g,ring='gloam',shield='freefire',supports=su,wp=13)
 (w/'cases.json').write_text(json.dumps(cases,indent=1));print(len(cases))
