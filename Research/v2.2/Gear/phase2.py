from create import *
from collections import defaultdict
droot=root/'engine-live/src/Data'; phelper=pr/'Research/v2.0/Root_Native/aff20.py';src2=phelper.read_text();ns=dict(data=droot,re=re,defaultdict=defaultdict);exec(src2[src2.index('def norm('):src2.index('manifest={}')],ns);shape=ns['shape'];norm=ns['norm']
def semantic(x):
 edits=[]
 for s in x.findall('Items/ItemSet/Slot'):
  it=getit(x,s.get('itemId'));lines=[]
  for l in it.text.splitlines():
   m=re.match(r'^((?:\{(?:desecrated|crafted|fractured)\})*)([^{}]+)$',l)
   if m and 'fire' in set.intersection(*(set(z[0]) for z in shape[norm(m[2])])) if m and shape.get(norm(m[2])) else False:
    edits.append((s.get('name'),m[2]));l=m[1]+'{tags:fire}'+m[2]
   lines.append(l)
  it.text='\n'.join(lines)+'\n'
 return edits
rub='\nRarity: RARE\nPhoenix Ruby\nRuby\nImplicits: 0\n12% increased Fire Damage\n12% increased Ignite Magnitude\n+1% to Maximum Fire Resistance\n9% increased Life Regeneration rate\n'
def voices(x,k,j):
 i=getit(x,21); s=x.find('Tree/Spec/Sockets')
 if k>2:i.text=re.sub('^Unique ID:.*\n','',i.text,flags=re.M).replace('Allocates 2 Sinister','Allocates '+str(k)+' Sinister')
 for o,n in enumerate([23960,39087][:k-2]):
  E.SubElement(s,'Socket',nodeId=str(n),itemId=str(30+o));it=E.SubElement(x.find('Items'),'Item',id=str(30+o));it.text=rub if o<j else getit(x,22).text
def helm(x,a,second):
 it=getit(x,4)
 # Ganja's real two-socket RG20 as chassis. New model with same unique rolls, changed augments only, exact donor kept in archive.
 it.text=other('Runeseeker-Ganja','Helmet');v=it.text
 v=re.sub('^Unique ID:.*\n','',v,flags=re.M)
 v=re.sub(r'Rune: .*?LevelReq: 50\nImplicits: 5\n.*?(?=Grants Skill: Level 20 Radiance)',lambda _: 'Rune: Raven-Touched Shard\nRune: '+second+'\nLevelReq: 60\nImplicits: 4\n{enchant}{rune}Raven-Touched\n{enchant}Allocates '+a+'\n{enchant}{rune}'+{'Perfect Body Rune':'+90 to maximum Life','Bear Idol':'10% increased Area of Effect','Perfect Glacial Rune':'+22% to Cold Resistance','Perfect Storm Rune':'+22% to Lightning Resistance','Soul Core of Tacati':'+13% to Chaos Resistance','Legacy of Greymake':'+50 to all Attributes'}[second]+'\n',v,flags=re.S)
 it.text=v
def setasp(x,old,new):asc(x,[old],[new])
def stepback(x,group,n):
 o=x.find('Tree/Spec/Overrides/AttributeOverride');nd=set(x.find('Tree/Spec').get('nodes').split(','));ks=group+'Nodes';ls=o.get(ks).split(',');st=o.get('strNodes').split(',')
 for a in [q for q in ls if q in nd][:n]:ls.remove(a);st.append(a)
 o.set(ks,','.join(ls));o.set('strNodes',','.join(st))
def aura(x,wp):
 s=next(s for s in x.findall('Skills/SkillSet/Skill') if s.find("Gem[@nameSpec='Withering Presence']") is not None);s.set('enabled','true');s[0].set('level',str(wp))
defs={q['id']:q for q in json.loads((w/'cases.json').read_text())};C=[];seen2={}
def v(b,a,second,k,j,mode,tweak='',sc=''):
 x=E.parse(w/'xml'/(b+'.xml')).getroot();md=defs[b]
 if a!='none':helm(x,a,second)
 if a!='none' and second=='Legacy of Greymake':
  assert md['shield']=='sun2';stepback(x,'int',7)
 edits=semantic(x)
 voices(x,k,j)
 if mode=='wither':aura(x,13)
 if tweak=='crit':setasp(x,13772,110)
 if tweak=='strdex':adjust_attr(x,6)
 if sc=='short':swapgem(x,'Eternal Flame II','Concentrated Area')
 if sc=='compact':swapgem(x,'Magnified Area II','Concentrated Area')
 if sc=='mid':swapgem(x,'Eternal Flame II','Ignite III')
 # parse source counts (includes implied passive grants, not counting jewel sockets as free).
 d=E.tostring(x);sha=hashlib.sha256(d).hexdigest()
 if sha in seen2:return
 code='L%04d'%len(C);seen2[sha]=code;C.append(dict(id=code,base=b,notable=a,helmAug=second,voices=k,extraRuby=j,mode=mode,tweak=tweak,support=sc or 'keep',semanticTags=edits,sha=sha))
 (w/'xml'/(code+'.xml')).write_bytes(d)
def phase():
 for b in ['J0000','J0010','J0014','J0015','J0024','J0025','J0026','J0027','J0035','J0045','J0055','J0065','J0071','J0076','J0078']:
  v(b,'none','none',2,0,'none')
 for b,aa,sec in itertools.product(['J0000','J0014','J0015','J0025'],["Fast Acting Toxins","Dominus' Providence","Catalysis","Volcanic Skin","Explosive Impact"],['Perfect Body Rune','Bear Idol']):
  v(b,aa,sec,2,0,'wither')
 for b,sec,vol,sup in itertools.product(['J0015','J0025'],['Perfect Body Rune','Legacy of Greymake'],[(2,0),(3,1),(4,0),(4,2)],['','compact','short']):v(b,'Fast Acting Toxins',sec,*vol,'wither',sc=sup)
 for b in ['J0014','J0015','J0025','J0027']:
  for a,sec in [("Dominus' Providence",'Perfect Glacial Rune'),("Dominus' Providence",'Perfect Body Rune'),("Catalysis",'Perfect Body Rune')]:
   v(b,a,sec,2,0,'wither','crit')
 for b in ['J0000','J0010','J0020','J0065','J0071','J0076','J0078']:
  v(b,'Catalysis','Perfect Body Rune',2,0,'wither','strdex')
 (w/'phase2.json').write_text(json.dumps(C,indent=1));print(len(C))
if __name__=='__main__':phase()
