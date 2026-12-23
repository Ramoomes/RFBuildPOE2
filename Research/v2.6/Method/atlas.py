"""Build atlas exclusively from Native extract.lua output. Empty value is deliberately unknown, NOT zero."""
import csv,json,re,sys,collections,itertools,hashlib,math
from pathlib import Path
P=Path(__file__).resolve().parents[1]; O=P/'Data';O.mkdir(exist_ok=True)
d=collections.defaultdict(list)
for line in (P/'Native/atlas_dev.ndjson.log').open():
 if line.startswith('ATLAS\t'):
  a,b,c=line.rstrip().split('\t',2);d[b].append(json.loads(c))
nodes={v['id']:v for v in d['NODE']};area={(x['id'],x['r']):set(x['n']) for x in d['AREA']};rad={x['id']:x for x in d['RAD']};root=d['ROOT'][0]['id']
def csvout(name,rows):
 rows=list(rows);h=tuple(dict.fromkeys(k for r in rows for k in r))
 with (O/(name+'.csv')).open('w') as f:
  w=csv.DictWriter(f,h);w.writeheader();w.writerows(rows)
def compact(v):return ';'.join(str(x) for x in sorted(v))
def tag(n):
 a=' '.join(n['stats']); t=[]
 for k,r in [('attribute',r'(?i)Strength|Dexterity|Intelligence|attribute'),('ignite',r'(?i)ignite|damaging ailment'),('fire/elemental',r'(?i)fire damage|elemental damage'),('light/aoe',r'(?i)Light Radius|Area of Effect'),('recovery',r'(?i)regenerat|recoup|recover'),('life/mitigation',r'(?i)maximum life|armour|block|damage reduction|maximum .*resistance|taken as'),('spirit',r'Spirit')]:
  if re.search(r,a):t.append(k)
 return ';'.join(t)
def allowed(k):
 n=nodes[k];return (n['type'] in ('Normal','Notable','Keystone','Socket') or k==root) and not n.get('asc') and not n.get('sinister')
def bfs(srcs):
 roots=sorted(srcs);q=collections.deque(roots);p={s:None for s in roots};dist={s:0 for s in roots}
 while q:
  u=q.popleft()
  for v in nodes[u]['links']:
   if v not in p and v in nodes and allowed(v):p[v]=u;dist[v]=dist[u]+1;q.append(v)
 return dist,p
def path(p,i):
 a=[]
 while i!=None:a.append(i);i=p[i]
 return a[::-1]
dist,prev=bfs([root]);M0={n['id'] for n in d['NODE'] if n['paid']};connected={root};q=[root]
while q:
 v=q.pop()
 for k in nodes[v]['links']:
  if k in M0 and k not in connected and allowed(k):connected.add(k);q.append(k)
dm,pm=bfs(connected); dis3={k for k in nodes if nodes[k]['type']=='ClassStart'}
sockets=sorted(n['id'] for n in d['NODE'] if n['type']=='Socket')
reg=[s for s in sockets if not nodes[s].get('sinister') and (s,1) in area and s in dist]
ks=sorted(n['id'] for n in d['NODE'] if n['type']=='Keystone')
csvout('Node_catalog',({'node':k,'name':n['name'],'type':n['type'],'x':n['x'],'y':n['y'],'ascendancy':n.get('asc'),'allocated_M000':int(n['paid']),'connected_paid_M000':int(k in connected),'stats':' | '.join(n['stats']),'tags_heuristic_only':tag(n),'links':compact(n['links'])} for k,n in sorted(nodes.items())))
csvout('Socket_geometry',({'socket':s,'name':nodes[s]['name'],'kind':'ordinary' if s in reg else ('sinister' if nodes[s].get('sinister') else 'not_Warrior_reachable'),'x':nodes[s]['x'],'y':nodes[s]['y'],'warrior_points_cost':dist.get(s),'path_from_Warrior_including_start_socket':'/'.join(map(str,path(prev,s))) if s in dist else '', 'M000_incremental_cost':dm.get(s),'path_from_M000':'/'.join(map(str,path(pm,s))) if s in dm else '', 'M000_allocated':int(nodes[s]['paid'])} for s in sockets))
with (O/'Socket_rings.jsonl').open('w') as f:
 for s in sockets:
  for rid,r in sorted(rad.items()):
   ids=area.get((s,rid),set());rr={'socket':s,'radius':rid,'inner':r['inner'],'outer':r['outer'],'label':r['label'],'smith_eligible':(s in reg and rid<=12),'all_native_node_ids':sorted(ids),'normal':sorted(k for k in ids if nodes[k]['type']=='Normal'),'notable':sorted(k for k in ids if nodes[k]['type']=='Notable'),'keystones':sorted(k for k in ids if nodes[k]['type']=='Keystone'),'M000_allocated':sorted(ids&M0)};f.write(json.dumps(rr,sort_keys=True,separators=(',',':'))+'\n')
forbidden={'Acrobatics','Dance with Death','Walker of the Wilds'}
keys=[k for k in ks if nodes[k]['name'] not in forbidden]
csvout('FromNothing_domains',({'anchor_keystone':k,'name':nodes[k]['name'],'native_small_radius':1000,'host_independent':True,'granted_nodes_still_cost_points':True,'native_geometry_all':compact(area.get((k,1),set())),'eligible_main_nodes':compact(z for z in area.get((k,1),set()) if z in dist and nodes[z]['type'] in ('Normal','Notable','Keystone'))} for k in keys))
csvout('Overlapping_radius_pairs',({'socket_A':i,'socket_B':j,'radius_A':ra,'radius_B':rb,'shared_count':len(c),'allocated_shared_M000':len(c&M0),'nodes':compact(c)} for i,j in itertools.combinations(reg,2) for ra,rb in itertools.product([1,3,4],[1,3,4]) if (c:=area[i,ra]&area[j,rb])))
common='https://poe2db.tw/us/Jewels'
remarks={'The Adorned':'Buffs corrupted magic jewels in ordinary sockets (cultivated variant: corrupted rare, lower magnitude). No bonus to Sinister sockets. Cost includes ordinary socket and displaced jewel.', 'Controlled Metamorphosis':'Variable annulus, directly spend one passive point per picked node. Nodes in the hollow centre cannot be picked; resistance penalty; removes travel only if dependent allocation stays legal.', 'Grand Spectrum':'One shared limit of three across Ruby/Emerald/Sapphire; evaluate 2% Life, 2% Spirit, or +6% elemental resistance times total Spectrum count. Requires three real regular slots for triple effect.', 'Split Personality':'Allows second specified class start; the Warrior start is redundant. Does not grant the second ascendancy or points. Corrupted; candidate path must pay every intervening node.', 'Voices':'2/3/4 extra Sinister sockets. Radius, uniques and socket-effect amplification are invalid inside those slots.', 'Heroic Tragedy':'Historic limit shared with Undying Hate. Fixed conqueror-dependent Keystone; seed-resolved notable changes require actual current mapping, not arbitrary perfect notables.', 'Undying Hate':'Shared Historic cap; Abyss Tribute & Keystone are distinct. Amanamu defers loss, does not delete it; worn-out resources and recovery matter.', "Pale Sovereign's Demand":'Lesser/moderate/optional greater Affinities are distinct and require matching gear tags; absence of a greater mod is a valid roll. Exact triple unpriced.', 'Against the Darkness':'Two independent eligible stat lines on nearby allocated passives; compare occupied host swap and displaced jewel. Current small radius, not pre-0.2 large.', 'From Nothing':'Small radius around one named Keystone, NOT the physical host. It does not allocate the Keystone or its neighbours free. Everything is a test-only UI convenience and excluded.', 'Prism of Belief':'Prism list omits item-granted Radiance. Only a separately eligible active skill can receive levels. Corrupted; roll+skill must match.', 'Megalomaniac':'Two/three distinct allocatable notable rolls by item variant; no free duplicate of an already allocated notable. Exact triple listing needed.', 'Flesh Crucible':'One real allowed Keystone with associated drawback; never merge multiple Keystone options. Counts even when reduced stat hurts recovery or attributes.', 'Heart of the Well':'Base plus controlled desecrated prefix/suffix slots; match roll, side and limits. Same displayed name is not evidence for a specific four-mod item.'}
special={'Grand Spectrum':'Trial of the Sekhemas, Grand Spectrum unique reward chest (confirm individual market separately)','Split Personality':'Runes of Aldur (exact drop encounter not verified)','Voices':'Runes of Aldur (exact drop encounter not verified)','Heart of the Well':'Rise of the Abyssal (confirm exact current acquisition separately)'}
rows=[];mv=[]
for j in d['J']:
 lines=j['raw'].strip().splitlines();name,base=lines[:2];key=name+' ('+base+')';rads={'Controlled Metamorphosis':list(range(5,13)),'Against the Darkness':[1],'Undying Hate':[4],'Heroic Tragedy':[4]}.get(name,[0])
 raw='\n'.join(lines);source=next((re.sub(r'\w+\{([^}]+)\}',r'\1',z[8:]) for z in lines if z.startswith('Source: ')),special.get(name,'unknown'))
 variants=[z[9:] for z in lines if z.startswith('Variant: ') and 'QoL Test' not in z];allowed_versions=[z[9:] for z in lines if z.startswith('Version: ')]
 rows.append({'name':name,'base':base,'sources':common+'; https://poe2db.tw/us/'+name.replace(' ','_').replace("'",""),'acquisition':source,'drop_league_if_recorded':next((z[8:] for z in lines if z.startswith('League: ')),''),'league_listing_or_price':'not verified','native_template':True,'native_behavior_verified_in_all_contexts':False,'limit':next((z[12:] for z in lines if z.startswith('Limited to: ')),''),'radius_indices':compact(rads),'runtime_variants_excluding_QoL':len(variants),'published_variant_labels':' | '.join(variants),'version_labels':' | '.join(allowed_versions),'born_corrupt_in_template':'yes' if 'Corrupted' in lines else 'not fixed by template','possible_corruption':'do not conflate base Vaal/Architect or a hypothetical fit with target item existing; see Crafting registry','effect_and_legality':remarks[name]})
 for s in reg:
  for r in rads:
   ids=area.get((s,r),set());ns=[k for k in ids if nodes[k]['type'] in ('Normal','Notable','Keystone') and not nodes[k].get('asc')]
   mv.append({'jewel':key,'socket':s,'radius_index':r,'mechanic_domain':'named_keystone_join_FromNothing_domains' if name=='From Nothing' else ('socket-centred' if r else 'non-radial'),'nodes_geometric_native':len(ids) if r else None,'allocated_eligible_nearby_M000':sum(k in M0 for k in ns) if r else None,'allocated_notables_M000':sum(k in M0 and nodes[k]['type']=='Notable' for k in ns) if r else None,'useful_keyword_candidates_not_DPS':sum(bool(tag(nodes[k])) for k in ns) if r else None,'warrior_access_points':dist[s],'incremental_points_from_existing':dm[s],'points_inside_for_added_notables':'1 per selected node; no free allocation via radius' if name in ('Controlled Metamorphosis','From Nothing') else 'must already allocate for transformed node bonus' if r else 'not applicable','measured_DPS_delta':'','measured_defence_delta':'','opportunity_cost':'displaced host jewel or paid route and refunded alternatives; per-build paired tests separate'})
csvout('Unique_jewels',rows);csvout('Jewel_socket_matrix',mv)
regnotes={'reg':len(reg),'sockets':len(sockets),'matrix':len(mv),'unique_names':len(set(x['name'] for x in rows)),'unique_name_bases':len(rows),'keystone_anchors':len(keys),'tree_m000_usable_nodes':len(connected),'node_catalog':len(nodes),'inaccessible_public_slotids':'two raw jewelSlots IDs have no isSocket in parsed tree; identified separately from all native Socket nodes','nonordinary':[(s,nodes[s]['name']) for s in sockets if s not in reg]}
print(json.dumps(regnotes))
(P/'Data/coverage.json').write_text(json.dumps(regnotes,indent=2,ensure_ascii=False))
