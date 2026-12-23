from pathlib import Path
import sys,json,hashlib,xml.etree.ElementTree as E,csv
P=Path(sys.argv[1]);D=P/'deliver';V=P/'finalqa'
def lines(name,flag):return [l.split('\t') for l in (V/name).read_text().splitlines() if l.startswith(flag+'\t')]
def js(path,tag):return [json.loads(l.split('\t',1)[1]) for l in path.read_text().splitlines() if l.startswith(tag+'\t')]
r=E.parse(D/'Kitava_RF_v2.2.xml').getroot()
n=len(r.findall('Tree/Spec'));assert n==174
qa={}
eng=['engine-live','engine-stable-latest']
out=D/'verification/v2.2'
for u in eng:
 imp=lines('IMPORT_'+u+'.log','IMPORT_RESULT')
 assert len(imp)==1 and int(imp[0][3])==n and int(imp[0][2])==(D/'Kitava_RF_v2.2.xml').stat().st_size,imp
 check=js(V/f'QA_{u}.log','GATE_JSON'); native=js(V/f'QA_{u}.log','NATIVE_RESULT')
 assert len(check)==len(native)==n-156 and [x['index'] for x in check]==list(range(157,n+1)),(u,len(check),len(native))
 found=V/(f'REOPEN_{u}_corrected.log' if (V/f'REOPEN_{u}_corrected.log').is_file() else f'REOPEN_{u}.log')
 reopened=js(found,'REOPEN_JSON')
 assert len(reopened)==3 and 'REOPEN_RESULT\t156\t18\t174' in found.read_text(),(u,'reopen',len(reopened))
 peak=js(V/f'Peak_{u}.log','MODEL_JSON');assert len(peak)==4
 assert all(r['native']['points']==123 and r['native']['asc']==8 for r in peak)
 qa[u]=dict(master_import=True,loadouts=n,new_gear_gates=len(check),new_native_metrics=len(native),save_reopen_and_REC_switch=True,later_peaks=len(peak))
 assert 'LuaError' not in (V/f'QA_{u}.log').read_text()
for kind,nrec in [('Peak',4),('Convergence',5),('Martyr',1)]:
 L=js(V/f'{kind}_engine-live.log','MODEL_JSON');S=js(V/f'{kind}_engine-stable-latest.log','MODEL_JSON')
 assert L==S and len(L)==nrec,(kind,len(L),len(S))
 if kind=='Martyr':assert L[0]['native']['points']==124
 if kind=='Convergence':assert all(x['native']['points']==123 for x in L)
e=P/'root/Engine'
assert js(e/'Finalists_CurrentDev.log','MODEL_JSON')==js(e/'Finalists_CurrentStable.log','MODEL_JSON')
for group,name in [('Planner_extra.log',6),('Planner_peak.log',4),('Planner_convergence.log',5)]:
 assert len(lines(group,'PLANNER_RESULT'))==name
f=out/'Final_Native_QA.json';f.write_text(json.dumps(qa,ensure_ascii=False,indent=2)+'\n')
print(qa)
