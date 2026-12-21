import csv,json,sys
from pathlib import Path
a=Path(sys.argv[1])/'Adaptive_Progression'; t=a/'07_Transition_Guides'
for n in ('Index.json','Final_Readback.csv','Acceptance.json'):
 b=t/('Baseline_v30_'+n)
 if not b.exists(): b.write_bytes((t/n).read_bytes())
idx={}
for p in sorted(a.rglob('*.xml')):idx.setdefault(str(p.parent.relative_to(a)),[]).append(p.stem)
assert sum(map(len,idx.values()))==45
(t/'Index.json').write_text(json.dumps(idx,indent=2))
proof={r['profile']:r for r in csv.DictReader((a/'PROOF_MP1.csv').open())}
rows=list(csv.DictReader((t/'Baseline_v30_Final_Readback.csv').open()))
for r in rows:
 v=proof[r['id']];assert v['baseline_xml_sha256']==r['sha256'];r['original_native_xml_sha256']=r['sha256'];r['sha256']=v['practical_xml_sha256']
with (t/'Final_Readback.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
orig=json.loads((t/'Baseline_v30_Acceptance.json').read_text());orig.update(note='Original ten checks inherited: identical compute bytes. See PROOF_MP1.csv for this version, FINAL_ACCEPTANCE for session tests.',actual_client_test=False);(t/'Acceptance.json').write_text(json.dumps(orig,indent=2))
for n in ('START_RU.md','REPORT_RU.md'):
 p=a/n;b=a/('Baseline_v30_'+n)
 if not b.exists():b.write_bytes(p.read_bytes())
 p.write_text('## Практическая редакция MASTER PLAN 1.0\n\nАктуальный Index.json: 45 из 45 пресетов. В Final_Readback.csv два SHA: нового XML и исходного для нативного замера. Расчётные части не изменены, исправлены Notes и Planner. См. PROOF_MP1.csv и ../Planner_Install/INSTALL_RU.md. Базовые данные отмечены Baseline_v30_.\n\n'+b.read_text())
