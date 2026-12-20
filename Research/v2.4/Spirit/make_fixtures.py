"""Build isolated, non-portable v2.4 diagnostic fixtures by copying supplied PoB XMLs."""
import argparse, itertools as it, json, re, sys, zipfile
from pathlib import Path
from xml.etree import ElementTree as X
def cli():
 p=argparse.ArgumentParser()
 for x in ['catalog','archive','practical','max','out']: p.add_argument(x,type=Path)
 return p.parse_args()
def keyed(f,key):
 return json.loads(next(x.partition('\t')[2] for x in f.read_text().splitlines() if x.startswith(key+'\t')))
def main(a):
 G={}
 for x in keyed(a.catalog,'CATALOG').values():
  if not x['id'].startswith(('Metadata/Items/Gems/','Metadata/Items/Gem/')): continue
  key=x['name']
  if key not in G or (x['tier']>0 and not G[key]['tier']):G[key]=x
 O=a.out;O.mkdir(parents=True,exist_ok=True); provenance={}
 def gem(n,l=1):
  g=G[n]
  return dict(nameSpec=n,gemId=g['id'],skillId=g['effect'],variantId=g['variantId'],level=str(l),quality='0',enabled='true')
 def groups(r):
  return r.find('Skills/SkillSet')
 def gems(r,name):
  return next((g for g in groups(r).findall('Skill') if any(x.get('nameSpec')==name for x in g)),None)
 def src(r,label,n,l,ss=(),slot=None):
  a=dict(label=label,enabled='true',mainActiveSkill='1',mainActiveSkillCalcs='1',includeInFullDPS='false',set1='true',set2='false',set3='false')
  if slot:
   rr=gems(r,n)
   if rr is None:return None
   a.update(source=rr.get('source'),slot=rr.get('slot'))
  g=X.SubElement(groups(r),'Skill',a)
  X.SubElement(g,'Gem',gem(n,l))
  for s in ss:
   X.SubElement(g,'Gem',gem(*s) if isinstance(s,tuple) else gem(s))
  return g
 def only_support(g,ss):
  for x in list(g)[1:]:g.remove(x)
  for s in ss:X.SubElement(g,'Gem',gem(s))
 def clone(x):
  return X.fromstring(X.tostring(x))
 def save(r,mode,name,note):
  r.find('Build').set('mainSocketGroup','1')
  for i,g in enumerate(groups(r).findall('Skill')):
   g.set('includeInFullDPS','false')
   if i==0:g.set('enabled','true')
  X.ElementTree(r).write(O/(name+'.xml'),encoding='utf-8',xml_declaration=True)
  provenance[name]={'mode':mode,**note}
 def clean(x):
  r=clone(x)
  g=gems(r,'Radiance')
  assert g is not None
  for gg in list(groups(r)):
   if gg is not g and not gg.get('source'):groups(r).remove(gg)
  # Never benchmark default attacks as supported automation.
  for gg in list(groups(r)):
   if gg is not g and (gg.get('slot')!='Weapon 1' or gg.find('Gem[@nameSpec="Solar Orb"]') is None):groups(r).remove(gg)
  assert g is list(groups(r))[0] or (groups(r).remove(g) or groups(r).insert(0,g) is None)
  return r
 Q=X.parse(a.practical).getroot()
 endR=clean(Q)
 # Ensure Int for high-level Endgame-only curse/Spirit options with a documented one-time neutral allocation change; same control and variants.
 ao=endR.find('Tree/Spec/Overrides/AttributeOverride')
 st=ao.get('strNodes').split(','); ns=ao.get('intNodes').split(',')
 ao.set('intNodes',','.join(ns+st[-8:]));ao.set('strNodes',','.join(st[:-8]))
 # Change only Spirit supply in native harness; all below are native costs.
 PR='Q048 same gear; 8 path attributes STR→INT on control and variants; Spirit supply 220 fresh experiment only.'
 endbases={'BASE':[], 'T':[('Time of Need',20,())], 'W':[('Withering Presence',20,())],
  'O':[('Overwhelming Presence',20,())], 'G':[('Ghost Dance',12,())], 'D':[('Wind Dancer',12,())],
  'R':[('Raging Spirits',20,())], 'M':[('Mana Remnants',20,())], 'A':[('Attrition',13,())], 'H':[('Herald of Ash',20,())],
  'S':[('Siphon Elements',20,())],
  'BD':[('Blasphemy',20,(('Despair',20),))], 'BE':[('Blasphemy',20,(('Enfeeble',20),))], 'BT':[('Blasphemy',20,(('Temporal Chains',20),))],
  'BA':[('Blasphemy',20,(('Elemental Weakness',20),))]}
 endcombos=['TW','TO','TG','TD','TM','TR','WO','WD','WG','WTBD','WBD','WBE','WBT','TBD','TBE','TBT','TBEG','TBDO','TBDG','TWG','TWO','TWD','TBDWG']
 def parse(s):
  return [y for x in re.findall(r'B[DTEA]|[A-Z]',s) if x in endbases for y in endbases[x]]
 for key,auras in list(endbases.items())+[(k,parse(k)) for k in endcombos]:
  for extras in [(),('Clarity I',),('Clarity II',),('Vitality I',),('Vitality II',),('Cannibalism I',),('Cannibalism II',),('Herbalism I',),('Herbalism II',),('Clarity I','Vitality I'),('Clarity II','Vitality II'),('Vitality I','Cannibalism I'),('Vitality II','Cannibalism I'),('Clarity I','Herbalism I'),('Cooldown Recovery II',)]:
   # Avoid generating >250 identical axis products; cover base, singleton benchmark and focused critical combinations.
   if key not in ('BASE','T','W','TW','BD','BE','WBD','TBE','TBD','WBE','WTBD','TBDO') and extras not in ((),('Vitality I',),('Vitality II',)):continue
   if extras==('Cooldown Recovery II',) and not any(x[0]=='Time of Need' for x in auras):continue
   if key=='BASE' and len(extras)>1: continue
   r=clone(endR); chain=[]
   for i,(skill,lev,ss) in enumerate(auras):
    sp=ss+((extras) if i==0 else ())
    src(r,skill,skill,lev,sp);chain.append([skill,lev,sp])
   if not auras and extras:
    z=gems(r,'Radiance');old=tuple(i.get('nameSpec') for i in list(z)[1:]);keep=old[:-len(extras)];only_support(z,keep+extras);chain.append(['Radiance',0,keep+extras])
   name='SP_'+key+('_'+'_'.join(x.replace(' ','') for x in extras) if extras else '')
   save(r,'spirit',name,{'build':PR,'auras':chain,'toolBudget':220})
 for names in [('Clarity I','Clarity II'),('Clarity I','Clarity I'),('Vitality I','Vitality II'),('Vitality I','Vitality I'),('Cannibalism I','Cannibalism II'),('Cannibalism I','Cannibalism I')]:
    # Engine audit negative controls, intentionally illegal/redundant. Never promote or export.
    r=clone(endR)
    src(r,'Time of Need','Time of Need',20,[names[0]]);src(r,'Withering Presence','Withering Presence',20,[names[1]])
    name='NEG_'+'_'.join(x.replace(' ','') for x in names)
    save(r,'spirit_neg',name,{'build':PR,'auras':names,'toolBudget':220})
 with zipfile.ZipFile(a.archive) as zz:
  for lev,tier in [(16,1),(20,2),(25,2),(35,3),(50,4),(65,5),(100,5)]:
   x=X.fromstring(zz.read(f'Campaign-REC-v1.3/Kitava-L{lev:03}-rec.xml'))
   try:r0=clean(x)
   except AssertionError:continue
   p={
   1:['Fire Attunement','Ignite I','Eternal Flame I','Magnified Area I','Swift Affliction I'],
   2:['Fire Attunement','Searing Flame I','Ignite I','Eternal Flame I','Magnified Area I','Swift Affliction I','Wildfire'],
   3:['Fire Attunement','Searing Flame II','Ignite II','Eternal Flame II','Magnified Area II','Swift Affliction II','Wildfire'],
   4:['Fire Attunement','Searing Flame III','Ignite II','Eternal Flame II','Magnified Area II','Swift Affliction II','Wildfire'],
   5:['Fire Attunement','Searing Flame III','Ignite III','Eternal Flame II','Magnified Area II','Swift Affliction II','Wildfire','Fire Mastery','Inferno','Expanse']}[tier]
   E=next(n for n in p if n.startswith('Eternal'))
   F=next((n for n in p if n.startswith('Searing')),'Fire Attunement')
   I=next(n for n in p if n.startswith('Ignite'))
   M=next(n for n in p if n.startswith('Magnified'))
   S=next(n for n in p if n.startswith('Swift'))
   options={(),*(tuple([i]) for i in p)}
   for ii in [[F,I,E,M,S,'Fire Attunement'],[F,I,S,M,E,'Fire Attunement'],[F,'Fire Attunement',E,M,I,S],[F,'Fire Attunement',S,I,M,E],[F,M,E,I,'Fire Attunement',S],[F,I,E,S,'Fire Mastery',M],[F,I,E,M,'Wildfire'],[F,I,E,'Fire Mastery','Inferno'],[F,I,E,'Expanse','Fire Attunement']]:
    ii=list(dict.fromkeys(t for t in ii if t in p))
    options.update(tuple(ii[:j]) for j in range(2,min(5,len(ii))+1))
   for j,ss in enumerate(sorted(options,key=lambda t:(len(t),t))):
    r=clone(r0);only_support(gems(r,'Radiance'),ss)
    save(r,'campaign_support',f'C{lev}_{j:02d}',{'level':lev,'tierCeiling':tier,'supports':ss})
   core={
    'Ember Fusillade':[['Controlled Destruction'],['Controlled Destruction','Rapid Casting I'],['Controlled Destruction','Rapid Casting I','Fire Attunement'],['Controlled Destruction','Rapid Casting I','Efficiency I'],['Controlled Destruction','Considered Casting','Fire Attunement'],['Controlled Destruction','Rising Tempest','Rapid Casting I'],['Controlled Destruction','Elemental Focus','Rapid Casting I'],['Controlled Destruction','Rapid Casting II','Efficiency II'],['Controlled Destruction','Rapid Casting II','Fire Mastery']],
    'Frost Bomb':[['Magnified Area I'],['Magnified Area I','Cooldown Recovery I'],['Magnified Area I','Cooldown Recovery II']],
    'Orb of Storms':[['Prolonged Duration I'],['Prolonged Duration I','Magnified Area I'],['Prolonged Duration II','Magnified Area II']],
    'Despair':[['Magnified Area I','Efficiency I'],['Efficiency I','Prolonged Duration I'],['Heightened Curse','Efficiency II']],
    'Elemental Weakness':[['Magnified Area I','Efficiency I'],['Efficiency I','Prolonged Duration I'],['Heightened Curse','Efficiency II']],
    'Firestorm':[['Controlled Destruction','Efficiency I'],['Controlled Destruction','Rapid Casting I','Prolonged Duration I'],['Controlled Destruction','Elemental Focus','Fire Mastery','Efficiency II']],
    'Flameblast':[['Controlled Destruction','Efficiency I'],['Controlled Destruction','Considered Casting','Rapid Casting I'],['Controlled Destruction','Elemental Focus','Rapid Casting II','Efficiency II'],['Controlled Destruction','Elemental Focus','Rapid Casting II','Fire Mastery','Efficiency II']],
   }
   for skill,supp in core.items():
    skillLevels=[v for v in G[skill]['levels'] if v[1]<=lev]
    if not skillLevels:continue
    # Test one safe unlock level and highest legal character level. Mana/attributes decide promotion; no automatic drop assumption.
    minL,maxL=skillLevels[0][0],skillLevels[-1][0]
    for level in set((minL,maxL)):
     for i,sups in enumerate([[]]+supp):
      if any(n not in G or G[n]['tier']>tier for n in sups):continue
      rr=clone(r0);g=src(rr,skill,skill,level,sups)
      save(rr,'campaign_active',f'A{lev}_{skill.replace(" ","")}_{level}_{i:02d}',{'level':lev,'tierCeiling':tier,'spell':skill,'gem_level':level,'supports':sups})
 (O.parent/'manifest.json').write_text(json.dumps(provenance,sort_keys=True,indent=2)+'\n')
if __name__=='__main__': main(cli())
