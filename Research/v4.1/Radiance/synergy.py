from pathlib import Path
import itertools,csv,json
P=Path(__file__).parent;G={x['name']:x for x in csv.DictReader((P/'Catalog.csv').open()) if x['types_ok']=='True'}
# Include pairs with individually dormant, count-sensitive, conversion, corpse, debuff and spread candidates. Exactly one Lineage per link in this lab.
core=['Ignite III','Eternal Flame II','Searing Flame III','Magnified Area II','Fire Attunement','Chaos Attunement','Cold Attunement','Lightning Attunement','Swift Affliction II','Inferno','Wildfire','Fiery Death','Embitter','Stormfire','Withering Touch','Fire Mastery','Scouring Flame',"Uhtred's Augury","Uhtred's Omen","Uhtred's Exodus","Xoph's Pyre","Varashta's Blessing","Dialla's Desire"]
def valid(a):
 fam=[f.strip() for n in a for f in G[n]['family'].split(',')]
 return len(set(fam))==len(fam) and sum(G[n]['tier']=='0' for n in a)<=1
a=['BASE','EMPTY']+core+[ '|'.join(x) for x in itertools.combinations(core,2) if valid(x)]
for x in itertools.combinations(core,3):
 if any(n in x for n in ["Uhtred's Augury","Xoph's Pyre"]) and valid(x):a+=['|'.join(x)]
(P/'synergy.txt').write_text('\n'.join(a)+'\n')
