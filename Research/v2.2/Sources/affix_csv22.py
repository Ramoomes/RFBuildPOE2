import json,csv,gzip,sys,re
from pathlib import Path
P=Path(sys.argv[1] if len(sys.argv)>1 else '/tmp/kitava-v22')/'root'/'Engine'
data={};bases={}
for l in (P/'AffixesRaw.log').open():
 if l.startswith(('BASE\t','AFFIX\t')):
  k,row=l.rstrip('\n').split('\t',1);v=json.loads(row)
  if k=='BASE':bases[v['key']]=v
  else:data[(v['pool'],v['id'])]=v
def csvwr(path,rows):
 with (gzip.open(path,'wt',encoding='utf-8-sig',newline='') if path.suffix=='.gz' else path.open('w',encoding='utf-8-sig',newline='')) as f:
  w=csv.writer(f);w.writerows(rows)
csvwr(P/'Base_Tag_Groups.csv', [['tag_group','slot_or_type','subtype','tags','bases']]+[[k,v['type'],v.get('subtype',''),'|'.join(v['tags']),'|'.join(sorted(set(v['bases'])))] for k,v in sorted(bases.items())])
header=['source_pool','modifier_id','side','raw_base_minimum_level','exclusive_group','generated_affix','lines','tags','rule_weights','rule_weight_multipliers','positive_groups','positive_types','Radiance_use']
def label(t):
 if re.search(r'over time|non.damaging|penetrat|on hit|with hits|when .* hit|after .* hit|gain as extra.*attack|while attacking',t):return 'verify actual hit/applicability; no unconditional credit'
 if re.search(r'ignite|light radius|damage as extra fire|(?:damaging )?ailment magnitude|fire damage|level of all .*?(?:skill|gem)|damage taken',t):return 'offense screening; native A/B required'
 if re.search(r'resistan|life|armor|armour|ward|attribute|shield|stun',t):return 'protection or equip gate'
 return ''
rs=[header];cond=[header]
for (a,b),v in sorted(data.items()):
 elig=v.get('eligibility',[]);lines=v.get('desc',[]);t=' '.join(lines).lower()
 row=[a,b,v.get('side',''),v.get('ilvl',''),v.get('group',''),v.get('affix',''),' ^ '.join(lines),'|'.join(v.get('tags',[])),json.dumps(list(zip(v.get('weightKeys',[]),v.get('weightVals',[])))),json.dumps(list(zip(v.get('weightMultiplierKeys',[]),v.get('weightMultiplierVals',[])))), '|'.join(elig),'|'.join(sorted({e.split('|',1)[0] for e in elig})),label(t)]
 rs.append(row)
 if row[-1].startswith('offense') or (row[-1].startswith('verify') and re.search(r'ignite|fire|shock|exposure|curse|ailment|damag',t)):cond.append(row)
csvwr(P/'Affix_All_POE2_027.csv.gz',rs)
csvwr(P/'Affix_Radiance_Screen.csv.gz',cond)
print(len(bases),len(rs)-1,len(cond)-1)
