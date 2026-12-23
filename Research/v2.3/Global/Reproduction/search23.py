"""Build variants from the actually shipped v2.2 XML, not manual descriptions."""
import xml.etree.ElementTree as E,itertools,hashlib,json,re,sys,copy
from pathlib import Path
P=Path(__file__).resolve().parent;prior=P.parent/'previous';basep=prior/'Research/v2.2/Gear/Finalists';out=P/'xml';out.mkdir(exist_ok=True);exp=[]
def item(x,id):return x.find(f"Items/Item[@id='{id}']")
def runes(x,mode):
 it=item(x,1);lines=it.text.splitlines()
 assert any('Emergent Possibility' in l for l in lines)
 if mode=='original':return
 # original Cloak has two sockets; rewrite all existing rune lines/merged implicits, preserving enchant +38 to maximum Life
 ss={'wolf':("The Greatwolf's Rune of Willpower","15% of Damage is taken from Mana before Life"),'eye':("Tecrod's Gaze","Regenerate 1.5% of maximum Life per second"),'life':('Perfect Body Rune',"+90 to maximum Life"),'chaos':('Emergent Possibility',"15% of Chaos Damage from Hits taken as Damage of a random Element"),'jiq':('Soul Core of Jiquani','5% increased maximum Life')}
 a,b=(ss[k] for k in mode.split('+'));first=next(i for i,l in enumerate(lines) if l.startswith("Rune:"));last=next(i for i,l in enumerate(lines) if l.startswith("{enchant}+38"))
 lines[first:last]=['Rune: '+a[0],'Rune: '+b[0],'LevelReq: 60','Implicits: 3','{enchant}{rune}'+a[1],'{enchant}{rune}'+b[1]];it.text='\n'.join(l for l in lines if not l.startswith('Unique ID:'))+'\n'
def getg(x,k):return x.find(f"Skills/SkillSet/Skill/Gem[@nameSpec='{k}']")
def mk_support(x,sup):
 t=E.parse(basep/'N0002.xml').getroot();tree=E.parse(basep/'Y005.xml').getroot()
 g=x.find('Skills/SkillSet/Skill')
 for j in list(g.findall('Gem')):g.remove(j)
 for j in (t if sup in ('long','longcompact') else tree).find('Skills/SkillSet/Skill').findall('Gem'):
  u=copy.deepcopy(j)
  if u.get('nameSpec')=='Concentrated Area' and sup=='wide':u=copy.deepcopy(getg(t,'Magnified Area II'))
  if u.get('nameSpec')=='Magnified Area II' and sup=='longcompact':u=copy.deepcopy(getg(tree,'Concentrated Area'))
  g.append(u)
def he(x,allocation):
 it=item(x,4)
 if allocation!='baseline':it.text=re.sub(r'(?m)^\{enchant\}Allocates .+$','{enchant}Allocates '+allocation,it.text)
def add(x,parts,id0='Q'):
 raw=E.tostring(x);sha=hashlib.sha256(raw).hexdigest()
 if sha in {r['sha256'] for r in exp}:return
 i=id0+str(len(exp)).zfill(3);(out/(i+'.xml')).write_bytes(raw);exp.append(dict(id=i,sha256=sha,**parts))
def adj(x,m):
 if not m:return
 it=item(x,9);it.text=it.text.replace('95% increased Ignite Magnitude','100% increased Ignite Magnitude')
def heart(x,mode):
 it=item(x,15);target='60% increased Armour from Equipped Body Armour'
 if mode=='life': it.text=it.text.replace(target,'3% increased maximum Life')
def assemble(b,sup='long',body='wolf+eye',heAlloc='baseline',shield='base',ring='base',sapphire=0):
 x=E.parse(basep/(b+'.xml')).getroot();runes(x,body);mk_support(x,sup);he(x,heAlloc);adj(x,True)
 if shield=='tower':
  # Tower shield present on N0002 uses Chernobog Legacy; replace this augment with an ordinary second Ox instead whenever Greymake is already equipped on the helm.
  it=item(x,13);it.text=item(E.parse(basep/'N0002.xml').getroot(),13).text
  if 'Legacy of Greymake' in item(x,4).text:
   it.text=it.text.replace("Rune: Legacy of Chernobog's Pillar","Rune: Ox Idol").replace("Implicits: 3","Implicits: 2").replace('15% increased Block chance','30% increased Block chance').replace('{enchant}{rune}Gain 1% of damage as Fire damage per 2% Chance to Block\n','')
 if ring=='life30':
  it=item(x,8)
  if '60% increased Damage' in it.text:
   it.text=it.text.replace('60% increased Damage','30% increased Damage').replace('{tags:fire}40% increased Fire Damage','{tags:life,resource}+125 to maximum Life\n{tags:fire}40% increased Fire Damage')
 if sapphire:
  for k in [19,20,24,22][:sapphire]:
   it=item(x,k);it.text='\nRarity: RARE\nMana guard\nSapphire\nImplicits: 0\n12% increased Elemental Damage\n12% increased Magnitude of Ailments you inflict\n9% increased Duration of Damaging Ailments on Enemies\n6% of Damage is taken from Mana before Life\n'
 return x
if __name__=='__main__':
 for b,sup,body in itertools.product(['Y005','Y017','N0002'],['long','wide','compact'],['original','wolf+eye','wolf+jiq','wolf+chaos']):
  d=dict(b=b,sup=sup,body=body);add(assemble(**d),d)
 for b,sh,sup,heT,ring in itertools.product(['Y005','N0002'],['base','tower'],['long','wide'],['Catalysis','Vampiric Transfusion','baseline'],['base','life30']):
  d=dict(b=b,shield=sh,sup=sup,heAlloc=heT,ring=ring);add(assemble(**d),d)
 for b,sup,s in itertools.product(['Y005','N0002'],['long','compact'],[1,2]):
  d=dict(b=b,sup=sup,sapphire=s,body='wolf+eye');add(assemble(**d),d)
 (P/'manifest1.json').write_text(json.dumps(exp,indent=1));print(len(exp))
