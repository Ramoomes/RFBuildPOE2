"""Build matched comparisons and exact two-engine cells; refuses incomplete or changed receipts."""
import argparse,csv,hashlib,io,json,math
from pathlib import Path
from zipfile import ZipFile
a=argparse.ArgumentParser();a.add_argument('--v33',type=Path,required=True);a.add_argument('--v31',type=Path,required=True);a.add_argument('--fixtures',type=Path,required=True);a.add_argument('--stable',type=Path,required=True);a.add_argument('--dev',type=Path,required=True);a.add_argument('--out',type=Path,required=True);p=a.parse_args();p.out.mkdir(exist_ok=True,parents=True)
def log(path):
 return {r['id']:r for r in [json.loads(s.split('\t',1)[1]) for s in path.read_text().splitlines() if s.startswith('REOPEN24\t')]}
st=log(p.stable);dv=log(p.dev); m=json.loads((p.fixtures/'manifest.json').read_text());assert len(st)==len(dv)==len(m)==9
cv=('light','active','duration','radius','ehp','regen','resists','pools','required','attributes','spirit','points','asc','applied','illegal')
assert set(st)==set(dv)=={r['id'] for r in m}
for k,r in st.items():assert [r[c] for c in cv]==[dv[k][c] for c in cv],k
def sz(x):return '/'.join(map(str,x))
def passes(r):return all(i>=j for i,j in zip(r['attributes'],r['required'])) and r['spirit']>=0 and not r['illegal']
def nativeline(r):
 return {'id':r['id'],'model_active':r['light'],'native_active':r['active'],'ignite_s':r['duration'],'one_ignite':r['light']*r['duration'],'dry_phys':r['pools']['drained']['Physical'],'ehp':r['ehp'],'regen':r['regen'],'radius':r['radius'],'resists':sz(r['resists']),'attributes':sz(r['attributes']),'requirements':sz(r['required']),'spirit_free':r['spirit'],'tree_points':r['points'],'requirements_pass':passes(r),'numeric_pin_parity':'STABLE_DEV_EXACT'}
def csvout(name,lines):
 with (p.out/name).open('w') as f:
  w=csv.DictWriter(f,fieldnames=list(lines[0]));w.writeheader();w.writerows(lines)
csvout('Weapon_Transition_Native.csv',[nativeline(r) for r in st.values()])
(p.out/'Weapon_Transition_Proof.json').write_text(json.dumps({'pins':{'stable':'fe64d19f40608af7595d4a737441c7651aa33e2f','dev':'4ca8cb203a5220c38c9be970bf7124c62391b790'},'numeric_fields_exact':list(cv),'manifest':m,'scope':'Radiance already applied, zero Wither, no temporary flags, not a Solar Orb/clear simulation.'},ensure_ascii=False,indent=2))
for n,rs in [('Stable',st),('Dev',dv)]: (p.out/f'Weapon_Transition_{n}.ndjson').write_text(''.join(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n' for d in rs.values()))
archive={'v33':ZipFile(p.v33),'v31':ZipFile(p.v31)}
reads={}
def tab(z,file,id):
 raw=archive[z].read(file);reads[f'{z}:{file}']=hashlib.sha256(raw).hexdigest()
 return {r[id]:r for r in csv.DictReader(io.StringIO(raw.decode('utf-8-sig')))}
M=tab('v33','Research/v3.3/Economy/Mid_Grid_Results.csv','id')
L=tab('v33','Research/v3.3/Economy/Milestone_Ladder.csv','profile')
A=tab('v33','Research/v3.3/Proof/Native_Alternatives.csv','id')
B=tab('v31','Research/v3.1/Ladder/Bridge_Ladder.csv','id')
def rel(table,k):
 r=table[k]
 maps=[
 (M,['model','native','one_ignite','ignite_s','dry','ehp','regen','radius','res'],'v3.3 Mid_Grid_Results'),
 (L,['model','native','one_ignite','ignite_s','depleted','ehp','regen','radius','resists'],'v3.3 Milestone_Ladder'),
 (A,['model_active','native_active','one_ignite','duration','dry_phys','ehp','regen','radiance_radius','resists'],'v3.3 Native_Alternatives'),
 (B,['corrected_active','native_active','one_ignite','ignite_s','depleted_physical','ehp','recovery','radius','resists'],'v3.1 Bridge_Ladder'),
 ]
 for t,keys,src in maps:
  if table is t: return keys,src,r
 if table is st:
  return ['model_active','native_active','one_ignite','ignite_s','dry_phys','ehp','regen','radius','resists'],'v3.4 Weapon_Transition_Native',nativeline(r)
 raise RuntimeError('unknown source')
def pair(goal,table,x,y,delta,guard):
 ks,src,v=rel(table,x);kd,_,q=rel(table,y);assert ks==kd
 b=[float(v[k]) for k in ks[:-1]];c=[float(q[k]) for k in ks[:-1]]
 keys=['model_active','native_active','one_ignite','ignite_s','dry_phys','ehp','regen','radius']
 return dict(milestone=goal,from_profile=x,to_profile=y,changed=delta,source=src,model_from=b[0],model_to=c[0],model_pct=(c[0]/b[0]-1)*100,**{f'delta_{k}':j-i for i,j,k in zip(b,c,keys)},resists_from=v[ks[-1]],resists_to=q[kd[-1]],guard=guard)
pairs=[
 pair(20000,st,'V34_ShieldShell_TST','V34_ShieldShell_AshShield','TST → Ashcaller + Tawhoan shield; fixed tree and other gear, weapon package not single affix','Keep TST if Solar Orb stronger in actual play; model only Radiance.'),
 pair(50000,st,'V34_ShieldShell_AshShield','V34_ShieldShell_5GShield','only wand; fixed simpler 20k shell','NEGATIVE: 88 INT below required 114; row is counterfactual not playable.'),
 pair(50000,st,'V34_ShieldShell_AshShield','V34_ShieldShell_5GShield_INT','weapon + 6 already allocated Strength attribute choices become Intelligence','Playable attribute control, 30 STR exchanged; not no-op, not same-skill damage from extra levels. Still below 50k.'),
 pair(50000,st,'V34_H117_TST','V34_H117_AshShield','two-hand TST → one-hand Ashcaller + the H117 shield; same H117 rest','Loss of active Solar Orb. The defence gain belongs to weapon package.'),
 pair(50000,st,'V34_H117_AshShield','V34_H117_5GShield','single wand swap, same H117 shield/tree/runes on other gear','114 INT and 25 DEX/121 STR in this model; capped gear and availability separate.'),
 pair(50000,B,'BR31_H117_R5Lesser_Int','BR31_H117_R5Greater_Int','5 Lesser → 5 Greater Desert, fixed H117','One exact socket layout; never add Ward or sixth slot from another.'),
 pair(100000,M,'R7__5L__F4','R7__5G__F4','5 Lesser → 5 Greater Desert, fixed R7','Does not measure H117→R7 migration.'),
 pair(100000,M,'R7__5G__F4','R7__5G__F4C','Chakra of Sight on +4 Fireflower, fixed R7','Ordinary amulet source; effects on radius and Ignite included.'),
 pair(150000,M,'D29__5G__F4','D29__5G__F4__2VNoPale','replace Pale with normal Ruby in D29','All non-jewel D29 property unchanged.'),
 pair(150000,M,'D29__5G__F4__2VNoPale','D29__5G__F4__2VNoPaleMegal','replace Megalomaniac with second normal Ruby in D29','Shows tradeoff between EHP and raw dry and life regen.'),
 pair(200000,M,'D29__5G__F4__2VNoPaleMegal','D29__5G__F6W__2VNoPaleMegal','one whole Fireflower +4 → exact +6/Chakra/+10 Spirit/107 self-hit','Not +Fire level alone; amulet also changes anoint and recoil.'),
 pair(250000,M,'D29__5G__F6W__2VNoPaleMegal','D29__6GW__F6W__2VNoPaleMegal','one whole Runeseeker (5G → actual 6G/Ward)','Whole wand variant, not a claim the sixth rune alone creates EHP.'),
 pair(400000,L,'True5_DeepFast_Ordinary4Chakra_Lesser','True5_DeepFast_Ordinary4Chakra_Greater','5 Lesser → 5 Greater Desert, same True5 +4/Chakra','Deep protection fails dry and EHP at both.'),
 pair(400000,A,'V33_P_0V_Glove','V33_P_0V_Decay','replace whole ordinary gloves with single-Katla Decay (no other edits)','Loss of dry threshold; do not call more DPS automatic improvement.'),
 pair(400000,A,'V33_P_0V_Decay','V33_P_0V_Decay_Protect_life','3 paid fire nodes → 3 life/defense nodes, same Decay gear','Protection restored numerically; exact inherited slots still HOLD.'),
 pair(400000,A,'V33_P_0V_Glove','V33_P_2V_Glove','whole no-Voices → 2-Voices socket jewel module, same regular gloves','Does not justify buying Voices; regen decreases 20.1/s.'),
 pair(500000,L,'True5_DeepFast_Ordinary4Chakra_Greater','True5_DeepFast_Original_Greater','whole +4 → historical +6 in True5, same 5 Greater','Reaches 500k active but EHP remains below 55k; does not measure DeepFast shell migration.'),
 pair(500000,B,'BR31_DeepFast_Lesser','BR31_DeepFast_Witness6G','same modeled DeepFast shell, 6 Lesser control → exact 6G/Ward donor configuration','Both counts six; receipt is whole-candidate diff not a loose regular-vs-Greater price.'),
 pair(750000,A,'V33_B0','V33_B_6G','same Deep M7, sole whole ware change to observed Ganja 6 Greater/Ward','Protected model >750k, full gear provenance remains HOLD.'),
]
csvout('Matched_Upgrade_Deltas.csv',pairs)
(p.out/'Comparison_Source_Hashes.json').write_text(json.dumps(reads,indent=2))
print('PASS',len(st),len(pairs))
