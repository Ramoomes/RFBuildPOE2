"""Produce all Public PoB stages from archived project progression plus pinned PoB metadata."""
import sys,json,glob,copy,re,base64,zlib,math
import xml.etree.ElementTree as E
from pathlib import Path
repo=Path(sys.argv[1]).resolve()
released=Path(sys.argv[4]).resolve() if len(sys.argv)>4 else None
out=Path(sys.argv[2]).resolve()
probe=Path(sys.argv[3])
data={}; nodes={}
for line in probe.read_text().splitlines():
 if line.startswith('NODE\t'):
  a=json.loads(line.split('\t',1)[1]);nodes[a['id']]=a
 if line.startswith('GEM\t'):
  a=json.loads(line.split('\t',1)[1]); g=a['name']; prev=data.get(g)
  if not prev or a['tier']>prev['tier']: data[g]=a
rec=repo/'previous'/'Campaign-REC-v1.3'
out.mkdir(exist_ok=True)
for d in ['PoB','Planner','Source']: (out/d).mkdir(exist_ok=True)
byrec=lambda lv: E.parse(rec/f'Kitava-L{lv:03}-rec.xml').getroot()
data['Radiance']['sourceKind']='Item'
data['Solar Orb']['sourceKind']='Item'
S=( ('Tree','Spec','activeSpec'),('Items','ItemSet','activeItemSet'),('Skills','SkillSet','activeSkillSet'),('Config','ConfigSet','activeConfigSet') )
START=47175
def glvl(name,cap): return min(cap,max(x['l'] for x in data[name]['levels'] if x.get('char',0)<=current_lv and (data[name].get('sourceKind') or ACTIVE_DROP[x['l']]<=area)))
def gem(name,lv,note):
 d=data[name]
 return E.Element('Gem',dict(nameSpec=name,gemId=d['id'],skillId=d['effect'],variantId=d['variant'],level=str(lv),quality="0",enabled="true",enableGlobal1="true",enableGlobal2="true",note=note))
def set_slot(x,slot,id): 
 for s in x.findall('Items/ItemSet/Slot'):
  if s.get('name')==slot: s.set('itemId',str(id));return
 E.SubElement(x.find('Items/ItemSet'),'Slot',dict(name=slot,itemId=str(id),active='false'))
def item_id(x,slot):
 return next((s.get('itemId') for s in x.findall('Items/ItemSet/Slot') if s.get('name')==slot),None)
def item_el(x,slot):
 return x.find(f"Items/Item[@id='{item_id(x,slot)}']")
def source_for(x,skill):
 slot={'Radiance':'Helmet','Solar Orb':'Weapon 1'}[skill]
 it=item_el(x,slot); text=it.text.strip().splitlines(); n=text[1]+', '+text[2]
 return slot,f'Item:{it.get("id")}:{n}'
DROP=[0,4,16,33,45,55]
ACTIVE_DROP=[0,1,4,7,11,15,19,23,27,32,37,42,47,53,59,62,62,62,62,62,62]
def roman(a): return ('','I','II','III','IV','V')[a]
def support_text(n,pos):
 d=data[n]
 k=d['tier']; quota=' / +5 '+['Str','Dex','Int'][d['color'].index(100)]+' capacity' if 100 in d['color'] else ''
 return f'#{pos} {n}: Uncut Support Gem {roman(k)} (area level {DROP[k]}+){quota}' if k else f'#{pos} {n}: Lineage; not cut from Uncut Support Gem'
def ggroup(x,name,lv,supports,role):
 meta={'enabled':'true','label':name,'mainActiveSkill':'1','set1':'true','set2':'true','set3':'true'}
 g=data[name]; assert len(supports)==len(set(supports))
 if name in ('Radiance','Solar Orb'):
  slot,src=source_for(x,name)
  meta.update(slot=slot,source=src)
  if name=='Solar Orb': meta.update(set2='false',set3='false')
  info=f'Item skill, effective PoB level {lv}; no Uncut Gem.'
 else:
  typ='Spirit' if g['tags'].get('persistent') else 'Skill'
  info=f'Min Uncut {typ} Gem L{g["tier"]}; recommended L{lv}.'
 a=E.SubElement(x.find('Skills/SkillSet'),'Skill',meta); a.append(gem(name,lv,info+' '+role))
 if name=='Solar Orb': a[0].set('gemId',g['gameId'])
 if name=='Rolling Slam':
  for k in ('StatSetIndex','StatSetCalcsIndex'): E.SubElement(a[0],k,{'grantedEffect':'RollingSlamPlayer','index':'2'})
 for i,n in enumerate(supports,1): a.append(gem(n,1,support_text(n,i)))
def trim_tree(x, lv, points, asc_cap, current_prev):
 sp=x.find('Tree/Spec');raw=[int(v) for v in sp.get('nodes').split(',') if v]
 merged=[]
 for n in (*current_prev,*raw):
  if n not in merged: merged.append(n)
 rawset=set(raw)
 # Use only the preserved template route, except deliberately retain valid prior points for smooth transition.
 eligible={n for n in merged if n in nodes and not nodes[n].get('asc') and nodes[n]['type'] not in ('ClassStart','Proxy','QuestReward') and not nodes[n]['stringId'].startswith('QuestFlag')}
 chosen=[START]
 while len(chosen)-1<points:
  frontier=set(k for i in chosen for k in nodes[i].get('linked',[]))-set(chosen)
  k=next((u for u in merged if u in eligible and u in frontier),None)
  if k is None: break
  chosen.append(k)
 if asc_cap:
  chosen += [5852,14960,57959]
  body=item_el(x,'Body Armour')
  if body is not None and 'Rarity: NORMAL' in (body.text or '') and lv>=35:
   chosen += [9988]
   chosen += [61039,9997,8525,60913,13772,110][:max(0,asc_cap-2)]
  if 9988 not in chosen and asc_cap>=4: chosen += [63401,48537]
 if not asc_cap:
  sp.set('ascendClassId','0');sp.set('ascendancyInternalId','');x.find('Build').set('ascendClassName','None')
 sp.set('nodes',','.join(map(str,chosen)))
 for ee in sp.findall('.//AttributeOverride'):
  for k in ('strNodes','dexNodes','intNodes'):
   ee.set(k,','.join(str(a) for a in chosen if str(a) in ee.get(k,'').split(',')))
 for jewel in sp.findall('.//Socket'):
  if jewel.get('nodeId') and int(jewel.get('nodeId')) not in chosen:
   p=next((n for n in sp.iter() if jewel in list(n)),None)
   if p is not None:p.remove(jewel)
 return chosen
def quest_cfg(x,area,spirit_n):
 sp=x.find('Tree/Spec')
 # 1.0 represents campaign bonuses as native non-point quest nodes, not archived Config variables.
 q=[]
 for condition,ident in [(area>=5,34570),(area>=15,17386),(spirit_n>=30,46213),
     (area>=30,49308),(spirit_n>=60,14354),(area>=36,49123),(area>=50,9654),
     (spirit_n>=100,55625),(area>=61,48343)]:
  if condition:q.append(ident)
 sp.set('nodes',sp.get('nodes')+''.join(','+str(n) for n in q))
 c=x.find('Config/ConfigSet')
 for it in list(c):
  k=it.get('name','')
  if k.startswith('quest'):c.remove(it)
  elif k=='enemyLevel':it.set('number',str(min(area,83)))
  elif k=='resistancePenalty':
   it.set('number',str(0 if area<17 else -10 if area<31 else -20 if area<46 else -30 if area<55 else -40 if area<62 else -50 if area<68 else -60))
def write_xml(p,x):
 E.indent(x)
 bb=E.tostring(x,encoding='utf-8',xml_declaration=True);p.write_bytes(bb)
 code=base64.urlsafe_b64encode(zlib.compress(bb,9)).decode().rstrip('=')
 assert zlib.decompress(base64.urlsafe_b64decode(code+'='*(-len(code)%4)))==bb
 p.with_suffix('.pob.txt').write_text(code+'\n')
def note(x,s):
 a=x.find('Notes')
 if a is None:a=E.SubElement(x,'Notes')
 a.text=s
def basic_gear(x,lv):
 h=x.find('Items/ItemSet')
 for a in list(h):
  h.remove(a)
 for a in x.findall('Items/Item'): x.find('Items').remove(a)
 items=[('Weapon 1','Wooden Club' if lv==1 else 'Smithing Hammer' if lv<=10 else 'Slim Mace'),('Body Armour','Rusted Cuirass' if lv==1 else 'Fur Plate')]
 for i,(slot,it) in enumerate(items,1):
  E.SubElement(x.find('Items'),'Item',id=str(i)).text='\nRarity: NORMAL\n'+it+'\n';set_slot(x,slot,i)
rows=[]; docs=[];current_prev=[]
# level, archived template, area gate, committed campaign passive points available, paid Ascendancy points, completed Spirit rewards
stages=[
 (1,16,1,0,0,0),(6,16,5,0,0,0),(10,16,9,0,0,0),(16,16,15,0,0,0),
 (20,20,17,4,0,30),(25,25,22,4,0,30),(26,25,23,4,0,30),
 (30,30,27,6,2,30),(35,35,32,8,2,30),(40,40,38,10,2,30),
 (45,45,43,10,2,60),(50,50,48,12,4,60),(52,50,50,12,4,60),(60,60,56,16,4,60),
 (65,65,61,18,6,100),(70,65,68,24,6,100),(75,75,68,24,6,100),
 (80,75,70,24,8,100),(85,85,75,24,8,100),(90,90,78,24,8,100),(95,95,81,24,8,100),(100,100,83,24,8,100)]
for current_lv,lv0,area,books,paid,spirit in stages:
 lv=current_lv;x=byrec(lv0)
 nm=f'L{lv:03}'
 title=f'{lv:03} | Public v2.5'
 x.find('Build').set('level',str(lv)); x.find('Build').set('characterLevelAutoMode','false');x.find('Build').set('mainSocketGroup','1')
 for section,tag,index in S:x.find(f'{section}/{tag}').set('title',title)
 current_prev=trim_tree(x,lv,lv-1+books,paid,current_prev)
 quest_cfg(x,area,spirit)
 skillset=x.find('Skills/SkillSet')
 for k in list(skillset):skillset.remove(k)
 skills=[]
 def g(name,level,sups,role):
  ggroup(x,name,level,sups,role)
  skills.append({'name':name,'level':level,'supports':sups,'role':role})
 if lv<16:
  basic_gear(x,lv)
  g('Rolling Slam',glvl('Rolling Slam',3),([] if lv==1 else ['Fire Attunement','Rage I']), 'Primary starter with mixed physical/fire Smithing Hammer; first damaging slam stat set in PoB. Rage needs melee hits.')
  if lv>=6:g('Boneshatter',glvl('Boneshatter',3),['Fire Attunement'],'Only when the target is primed for Heavy Stun; do not spam.')
 else:
  cur=item_el(x,'Helmet')
  cur.text=re.sub(r'^\d+% increased Evasion Rating$', '85% increased Evasion Rating',cur.text,flags=re.M) if lv<=35 else cur.text
  if lv<=35:
   cur.text=re.sub(r'^\+\d+ to maximum Life$', '+30 to maximum Life',cur.text,flags=re.M)
   cur.text=re.sub(r'^\+\d+% to Fire Resistance$', '+30% to Fire Resistance',cur.text,flags=re.M)
  # Use basic charm/flask method, not over-levelled historical flask simulations in Act 1.
  if lv<22:
   for slot,t in [('Flask 1','Medium Life Flask'),('Flask 2','Medium Mana Flask')]:
    a=item_el(x,slot)
    if a is not None:a.text='\nRarity: NORMAL\n'+t+'\n'
  rcap=int(re.search(r'Grants Skill: Level (\d+) Radiance',cur.text).group(1))
  rlevel=glvl('Radiance',rcap)
  # A conservative order for the default two sockets. No trade-dependent support is locked into campaign.
  supports=['Ignite III' if area>=55 else ('Ignite II' if area>=33 else 'Ignite I'), 'Eternal Flame II' if area>=33 else 'Eternal Flame I']
  if lv>=40:supports+=['Searing Flame III' if area>=45 else 'Searing Flame II']
  if lv>=65:supports+=['Magnified Area II']
  if lv>=95 and rcap>=20:supports+=['Fire Mastery']
  g('Radiance',rlevel,supports,'Helmet; walk across pack edges; circle back if not ignited.')
  emax=5 if lv<30 else 7 if lv<45 else 8 if lv<60 else 10 if lv<75 else 11
  has_black=any('Blackflame\n' in (z.text or '') for z in x.findall('Items/Item'))
  g('Ember Fusillade',glvl('Ember Fusillade',emax),['Controlled Destruction','Fire Attunement'], 'Manual fire hits; release several Embers, then move. Swap Fire Attunement for Rapid Casting I if movement or startup time matters more; do not add any Bolt or Ignite without its condition.')
  if not has_black:
   # Each number is the first enemy-level cap for the current Frost Bomb statset.
   limits=(0,20,23,25,29,32,36,39,43,47,52,56,61,66,72,74,76,78,100,100,100)
   need=next(i for i,m in enumerate(limits) if m>=area+2)
   avail=glvl('Frost Bomb',need)
   if limits[avail]>=area:
    g('Frost Bomb',avail,['Magnified Area I','Efficiency I'],f'Optional for fire route: Elemental Exposure at enemy L{limits[avail]} or below, Cold Infusion on detonation. Never anti-recovery or Chaos Exposure.')
  if 20<=lv<=52:
   g('Orb of Storms',glvl('Orb of Storms',6),['Magnified Area I','Efficiency I'],'Optional Shock/Lightning Infusion experiment only; remove if it adds buttons without measurable gains.')
  staff=item_el(x,'Weapon 1')
  so=re.search(r'Grants Skill: Level (\d+) Solar Orb',staff.text or '') if staff is not None else None
  if so:g('Solar Orb',glvl('Solar Orb',int(so.group(1))),['Controlled Destruction','Magnified Area I'],'Item skill; the measured pulse hit is separate from Radiance. Efficiency was neutral at zero native ManaCost. Swap Magnified Area for Fire Attunement only on stationary boss if desired.')
  black=has_black
  if spirit>=30:
   if black or lv<30:
    wrole=('1.0 Wither increases all damage over time taken, even without Blackflame. Ramp in range; zero stacks assumed when comparing pure Radiance. Blackflame preserves Wither while the target remains Ignited.' if black else 'Early offensive alternative once Gembloom +30 and Uncut Spirit L4 are in hand. Wither affects Fire or Chaos DoT in 1.0; requires ramp, not assumed in base DPS.')
    g('Withering Presence',glvl('Withering Presence',4 if lv<40 else 7),([] if spirit<60 else ['Vitality I','Clarity I']),wrole)
   elif lv>=30:g('Time of Need',8,([] if spirit<60 else ['Vitality I','Clarity I']),'Recovery; only after an Uncut Spirit Gem L8 is obtained. Before that, use compatible L4 Aura/support or keep Spirit unspent.')
  if black and area>=33 and lv>=40:g('Despair',9,['Magnified Area I','Efficiency I'],'Manual boss curse when using Blackflame; not assumed permanently active.')
  if lv>=90:
   # Native L13 Flameblast has 92 INT; the example Lapis Amulet needs a +5 INT improvement over REC.
   ring=item_el(x,'Ring 1')
   rtext=(ring.text or '').strip()
   if 'Blackflame\n' in rtext: ring=item_el(x,'Ring 2')
   ring.text=re.sub(r'^\+(\d+) to Intelligence$', lambda m:'+'+str(int(m[1])+5)+' to Intelligence',ring.text or '',count=1,flags=re.M)
   g('Flameblast',13,['Controlled Destruction','Elemental Focus'],'Alternative single-target button; only with L13 uncut, adequate INT and Mana. Replace Ember on boss when it wins.')
 note(x,f'Kitava RF v2.5 Public Edition • Level {lv}\nExpected area level {area}, not equivalent to character level.\nSee Progression.md, Campaign_Bonuses.md and the stage Planner.\nNo owner snapshot or research-only modifiers. Keep REC v1.3 separate.')
 docs.append((nm,title,x))
 rows.append(dict(id=nm,level=lv,area=area,template=lv0,book_points=books,asc_paid_cap=paid,completed_spirit=spirit,selected_nodes=current_prev,skills=skills))
# Additional route categories preserve exact item/tree fixture inputs; only attach previously verified source profiles.
for ident,rel,label in [
 ('MapsStarter','previous/Market/Progression/Replay/Route-D10_reuse_final-L70.xml','Entry maps progression fixture; prices are historical incremental estimates.'),
 ('BudgetEndgame','previous/Market/Progression/Replay/Route-Gold100-L100.xml','Gold100 route, historical incremental quote only.'),
 ('MidbudgetEndgame','previous/Market/Progression/Replay/Route-D10_reuse_final-L100.xml','Reuse route; no claim of complete current budget.'),
 ('AdvancedBalanced','new/Builds/Q048.xml','Practical wide D018 fallback when published v2.4 file is available; protect Mana/ES, no validated current basket.'),
 ('HighDefense','new/Builds/S024.xml','High defence F013 fallback when published v2.4 file is available; verify equipment cost before purchases.'),
 ('TechnicalOnly','new/Builds/Late/T018.xml','Exhibition E009 fallback when published v2.4 file is available; not a progression recommendation.'),
]:
 src=repo/rel
 pick={'AdvancedBalanced':'D018','HighDefense':'F013','TechnicalOnly':'E009'}.get(ident)
 if released and pick:
  src=released/'Research/v2.4/Builds/Standalone'/f'{pick}.xml'
  rel=f'Research/v2.4/Builds/Standalone/{pick}.xml'
  label=label.replace(' fallback when published v2.4 file is available','')
 x=E.parse(src).getroot()
 lv=int(x.find('Build').get('level')); title=f'{lv:03} | Public v2.5 {ident}'
 for section,tag,index in S:
  assert len(x.findall(f'{section}/{tag}'))==1
  x.find(f'{section}/{tag}').set('title',title)
 note(x,'Kitava RF v2.5 Public Edition: '+label+' No private character data. See READMEs and the price limitations.')
 docs.append((ident,title,x))
 rows.append(dict(id=ident,level=lv,source=rel,note=label))
for ident,title,x in docs: write_xml(out/'PoB'/f'{ident}.xml',x)
# Independent namespaces for loadout-bound IDs and item-granted group references in the clean master.
m=copy.deepcopy(docs[0][2]); maxitem=0
for section,tag,index in S:
 for n in m.findall(f'{section}/{tag}'):m.find(section).remove(n)
for i in m.findall('Items/Item'):m.find('Items').remove(i)
for ix,(ident,title,x) in enumerate(docs,1):
 rename={int(n.get('id')):maxitem+j for j,n in enumerate(x.findall('Items/Item'),1)}; maxitem+=len(rename)
 for n in x.findall('Items/Item'):
  n=copy.deepcopy(n);n.set('id',str(rename[int(n.get('id'))]));m.find('Items').append(n)
 for section,tag,index in S:
  n=copy.deepcopy(x.find(f'{section}/{tag}'))
  if section!='Tree':n.set('id',str(ix))
  for e in n.iter():
   for k in ['itemId','itemID']:
    v=e.get(k)
    if v and int(v) in rename:e.set(k,str(rename[int(v)]))
   v=e.get('source','')
   if v.startswith('Item:'):
    a,b,c=v.split(':',2)
    if int(b) in rename:e.set('source',f'{a}:{rename[int(b)]}:{c}')
  m.find(section).append(n)
note(m,'Public v2.5 only. Open the matching stage by Loadout, or import its independent level XML/code. Manual level if your PoB version does not update on Loadout switch. Historical REC remains separate and unchanged.')
write_xml(out/'Kitava_RF_v2.5_Public.xml',m)
(out/'Source'/'stage_manifest.json').write_text(json.dumps({'metadata':data,'stages':rows},ensure_ascii=False,indent=2)+'\n')
