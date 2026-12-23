from pathlib import Path
import csv,json,collections,sys
D=Path(sys.argv[1]); OUT=Path(sys.argv[2]);OUT.mkdir(parents=True,exist_ok=True)
def obj(f,tag):return [json.loads(s.partition('\t')[2]) for s in (D/f).read_text().splitlines()if s.startswith(tag+'\t')]
def key(r):return r['skill'],r['level'],r['base'],tuple(r['requested']),r['itemGlove']
def xc(f):return {key(x):x for x in obj(f,'ROW')}
def txt(a):return ' + '.join(map(str,a))
def save(f,d):
 if not d:return
 with (OUT/f).open('w',newline='',encoding='utf-8') as out:
  w=csv.DictWriter(out,fieldnames=list(d[0]));w.writeheader();w.writerows(d)
st,dev,w,c,s=[xc(x+'.log')for x in ['stable','dev','wide','combos','singles']]
validate=['hit','mana','effective','actual','r','duration','chaosdot','applied','pulse','target','attrs','req','base']
assert all(k in st and all(st[k].get(a)==r.get(a) for a in validate)for k,r in dev.items())
v=[{r['file']:r for r in obj('verify_'+e+'.log','VERIFY')}for e in ['stable','dev']];assert len(v[0])==20 and v[0]==v[1]
P=json.loads((D/'patches.json').read_text())
for p in P:
 for n in ('Solar','Ember'):
  a=v[0][str(p['level'])+'_'+n+'.xml']
  assert a['int']>=a['reqInt'] and a['dex']>=a['reqDex'] and a['str']>=a['reqStr'] and a['spirit']>=0
  assert abs(a['hit']-p['new_hit' if n=='Ember' else 'solar_new'])<1e-6
full={**s,**c,**w,**st};allkeep=[];cat={};skillreq=[]
for fn in ['stable','wide','singles','combos']:
 for x in obj(fn+'.log','CAT'):
  cat[x['skill']]=x['all']
for k,r in full.items():
 def val(x):return r.get(x,'')
 tier={a:b for a,b,*_ in cat[r['skill']]}
 allkeep.append(dict(char_level=r['level'],skill=r['skill'],raw_skill=r['base'],effective=r['effective'],mode=r['mode'],target=r['target'],target_class='Boss',supports=txt(r['requested']),tiers=txt(tier[n] for n in r['requested']),native_supports=txt(r['actual']),all_applied=r['applied'],skill_gem_str_dex_int=txt(r['gemreq']),char_str_dex_int=txt(r['attrs']),hit_native=val('hit'),chaos_dot_separate=r.get('chaosdot',0) if r['skill']in['Essence Drain','Contagion'] else 0,native_skill_dot_raw=val('skilldot'),duration=val('duration'),radius=val('r'),pulse_interval=val('pulse'),mana_per_use_PoB=val('mana'),mana_regen=val('manaRegen'),use_interval_not_cast_animation=val('cast'),cooldown=val('cooldown'),paired_dev=k in dev,level1_reference_gloves=k[-1],repro_groups=','.join(group for group,table in [('stable',st),('dev',dev),('wide',w),('combos',c),('singles',s)] if k in table)))
for z in P:
 skillreq.append(dict(stage=z['level'],skill='Ember Fusillade',source='Uncut Skill '+str(z['gem']),gem_level=z['gem'],min_char=z['minlvl'],min_int=z['int'],sockets=len(z['ember_supports']),priority=txt(z['ember_supports']),tiers=txt(dict((a,b) for a,b,*_ in cat['Ember Fusillade'])[n]for n in z['ember_supports']),previous=txt(z['ember_supports']),old_hit=z['old_hit'],new_hit=z['new_hit'],mana_before=z['mana_before'],mana_after=z['mana_after'],spirit=0,condition='upgrade same gem on holding adequate Uncut+INT; no reset; near boss only'))
 skillreq.append(dict(stage=z['level'],skill='Solar Orb',source='The Searing Touch equipped; no Uncut',gem_level=z['solar_level'],min_char='',min_int='',sockets=2,priority=txt(z['solar_supports']),tiers=txt(z['solar_tiers']),previous=txt(z['solar_original']),old_hit=z['solar_old'],new_hit=z['solar_new'],mana_before=0,mana_after=0,spirit=0,condition='existing 2 sockets; one placement at boss; check currently granted level; not guaranteed boss stays'))
save('Active_native_screen.csv',allkeep);save('Active_recommendations.csv',skillreq)
save('Support_compatibility.csv',[dict(skill=sk,support=a,tier=b if b>0 else 'nonordinary/verify source',native_family=txt(family) if isinstance(family,list) else family,attribute_color=col)for sk,z in cat.items()for a,b,family,col in z])
save('Fresh_XML_paired.csv',list({**a,'applied':txt(a['applied']),'r':a.get('r','')}for a in v[0].values()))
(OUT/'counts.json').write_text(json.dumps(dict(stable_main=len(st),dev_matched=len(dev),extra_skills=len(w),L65_combinations=len(c),L65_full_single_screen_plus_controls=len(s),total_unique=len(full),fresh_xml_checks_each=len(v[0]),native_skill_names=sorted(cat),catalog_entries=sum(map(len,cat.values())),static_only_not_verified_all=len([x for x in allkeep if not x['all_applied']])),indent=2))
