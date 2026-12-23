from pathlib import Path
import csv,json,hashlib,shutil,collections as C
W=Path(__file__).resolve().parent;O=W/'delivery';E=O/'Evidence';S=O/'Source';priv=O/'Private'; F=priv/'Frozen_Link_Specs';K=priv/'Selected';[p.mkdir(parents=True,exist_ok=True) for p in [E,S,F,K]]
def rows(name):return [json.loads(s) for s in (W/name).read_text().splitlines() if s]
def write(name,rr):
 with (E/name).open('w',newline='') as f:d=csv.DictWriter(f,fieldnames=list(rr[0]));d.writeheader();d.writerows(rr)
qa={}
for name in ['baseline','natural','refined','asc','gear']:
 a=rows(name+'_stable.jsonl');b=rows(name+'_dev.jsonl'); assert a==b and a,name
 qa[name]=dict(paired=len(a),all_fields_identical=True); write(name+'_paired.csv',a)
for f in ['tree_atlas.lua','measure.lua','runner.py','candidates.py','tactical.py','score.py','natural.py','refine.py','ascend.py','gear.py','finish.py']:shutil.copy2(W/f,S/f)
for f in ['Choices.csv','Screening.csv','gold.csv','asc_manifest.json','natural_manifest.json','refined_manifest.json','manifest.json']:shutil.copy2(W/f,E/f)
for l in range(45,91,5):shutil.copy2(W/f'private_inputs/L{l:03}_A.xml',F/f'Kitava-v41-L{l:03}.xml')
for nm in ['L70_damage_5','L70_recovery_5','L80_balanced_5']:shutil.copy2(W/f'private_natural/{nm}.xml',K/(nm+'.xml'))
for p in (W/'private_refined').glob('*.xml'):shutil.copy2(p,K/p.name)
q=list(csv.DictReader((E/'Screening.csv').open()));assert len(q)==296 and len({z['file'] for z in q})==296
qa['regular_tree']={'proposal_counts':dict(C.Counter(z['mode'] for z in q)), 'numerical_pass': dict(C.Counter(z['mode'] for z in q if not z['fails'])), 'all_screen_only_stable':True, 'caution':'Raw Choices.csv has no first-contact guard. C3 at L85/90 is not accepted: removes Incendiary.'}
qa['native_scope']="Inputs read by unmodified engine. Both stable and dev agree by exact JSON for all baseline/natural/refined/asc/gear rows. The root performs separate release replay."; (E/'QA.json').write_text(json.dumps(qa,indent=2))
shutil.copy2(W/'BASELINE_RU.md',O)
print(qa)
