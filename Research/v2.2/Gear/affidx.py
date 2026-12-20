from pathlib import Path as P
import re,csv,gzip,collections,json
w=P(__file__).resolve().parent; D=w/'Delivery'; data=w.parent/'engine-live/src/Data'
slots='amulet belt body boots focus gloves helmet jewel ring sceptre shield staff wand'.split()
bases={}
for sec in slots:
 for id,b in re.findall(r'itemBases\["([^"]+)"\] = \{(.*?)\n\}',(data/'Bases'/(sec+'.lua')).read_text(),re.S):
  field=lambda n: (m[1] if (m:=re.search(r'\n\s*'+n+r' = "([^"]*)"',b)) else '')
  tag=re.search(r'\btags = \{([^}]*)\}',b);bt=tuple(sorted(re.findall(r'(\w+)\s*=\s*true',tag[1]))) if tag else ()
  bases[(sec,id)]=(field('name'),bt,field('implicit'),(re.search(r'\bsocketLimit = (\d+)',b) or (0,''))[1])
rows=[]; cnt=collections.Counter()
def field(l,n):
 m=re.search(r'\b'+n+r' = "([^"]+)"',l);return m[1] if m else ''
def arr(l,n):m=re.search(r'\b'+n+r' = \{([^}]*)\}',l);return re.findall(r'"([^"]+)"|(-?\d+)',m[1])if m else []
with gzip.open(D/'Affix_By_Base.csv.gz','wt',encoding='utf-8',newline='')as of:
 out=csv.writer(of);out.writerow(['file','row','slot','mod_id','type','group_exclusion','min_ilvl','tier_key','affix_name','weight_key_selected','export_weight_not_odds','tags','mod_range','base_family_count','bases'])
 for fn in ['ModItem','ModJewel','ModBloodmarked','ModCorrupted','ModVeiled']:
  for idx,l in enumerate((data/(fn+'.lua')).read_text().splitlines(),1):
   m=re.match(r'\s*\["([^"]+)"\] = ',l)
   if not m:continue
   id=m[1];t=field(l,'type');group=field(l,'group');il=(re.search(r'\blevel = (\d+)',l)or('',''))[1];ak=[a for a,b in arr(l,'weightKey')];av=[int(b)for a,b in arr(l,'weightVal')];tags=[a for a,b in arr(l,'modTags')];ss=re.findall(r'"([^"]+)"',l.partition('statOrder')[0]);mod=[q for q in ss if q!=id and q!=t and q!=field(l,'affix')];z=collections.defaultdict(list)
   for (sec,baseid),(name,bt,imp,lim) in bases.items():
    if fn=='ModJewel' and sec!='jewel':continue
    for k,v in zip(ak,av):
     if k in bt:
      if v>0:z[(sec,k,v)].append(name)
      break
   for (sec,k,v),names in z.items():
    out.writerow([fn,idx,sec,id,t,group,il,id,field(l,'affix'),k,v,' '.join(tags),' / '.join(mod),len(names),' | '.join(names)]);cnt[sec]+=1
with (D/'Ring_Structures_And_Bases.csv').open('w',newline='') as f:
 out=csv.writer(f);out.writerow(['slot','base_id','base','normal_implicit','engine_socket_limit_ceiling','tags'])
 for (sec,id),(n,t,imp,lim) in bases.items():
  if sec in ('ring','amulet') or n in ('Blacksteel Gauntlets','Blacksteel Tower Shield','Warlord Cuirass','Lace Hood','Array Buckler','Vaal Greaves','Runeforged Ornate Mitts'):out.writerow([sec,id,n,imp,lim,' '.join(t)])
print(dict(cnt))
