"""Make a data-only comparison plus verified import artifacts, not a market or gameplay claim."""
from argparse import ArgumentParser
import base64,csv,hashlib,json,os,re,shutil,subprocess,sys,xml.etree.ElementTree as E,zlib
from pathlib import Path
A=ArgumentParser();A.add_argument('--root',type=Path,default=Path.cwd());A.add_argument('--out',type=Path,required=True);A.add_argument('--engine-root',type=Path);A.add_argument('--verified-only',action='store_true');A.add_argument('finals',nargs='*')
arg=A.parse_args(); W=arg.root; D=arg.out; D.mkdir(exist_ok=True); P=D/'Proof';S=D/'Source';F=D/'Finalists';(F/'PoB').mkdir(parents=True,exist_ok=True);(F/'Codes').mkdir(exist_ok=True);(F/'Planner').mkdir(exist_ok=True);P.mkdir(exist_ok=True);S.mkdir(exist_ok=True)
def digest(b):return hashlib.sha256(b).hexdigest()
def load_raw(path,prefix='REOPEN24'):
 if not path.exists():return {}
 r={}
 for s in path.read_text().splitlines():
  if not s.startswith(prefix+'\t'):continue
  try:q=json.loads(s.split('\t',1)[1]);r[q['id']]=q
  except ValueError: continue
 return r
rows={}; man={}
locs={'trials':'stable','witness':'witness','repair':'repaired','defence':'defended','xaerrr':'xaerrr','target':'target','refined':'refined','archive':'archive'}
for loc,n in locs.items():
 j=W/loc/'manifest.json'
 if not j.exists():continue
 for q in json.loads(j.read_text()):man[q['id']]=(loc,q)
 for k,v in load_raw(W/(n+'.log')).items():rows[k]=v
for fn in ['replacements.py','witnesses.py','repair.py','defence.py','xaerrr.py','target.py','refined.py','export.py']:
 if (W/fn).is_file():shutil.copyfile(W/fn,S/fn)
(P/'manifest.json').write_text(json.dumps({k:{'set':d,**v} for k,(d,v) in man.items()},ensure_ascii=False,indent=2))
def gate(r):
 return (r['pools']['drained']['Physical']>=12000 and r['ehp']>=55000 and r['regen']>=300 and r['radius']>=3.7 and r['resists']==[90,90,90,75] and r['spirit']>=0 and all(i>=j for i,j in zip(r['attributes'],r['required'])) and not r['illegal'] and r['points']<=123 and r['asc']<=8)
def legal(k):
 if k in ('V33_B_GlovePlain',) or '_F4GloveRing' in k:return 'NEGATIVE: ordinary item cannot retain unlocked Decay prefix without Katla'
 if 'NaturalCold' in k or 'AllNatural' in k:return 'NEGATIVE: +35% natural Chaos exceeds +27% ordinary ring ceiling'
 if k.startswith('V33_W_') and k.endswith('_Natural'):return 'NEGATIVE: +35% natural Chaos exceeds +27% ordinary ring ceiling'
 if k.startswith(('V33_D_', 'V33_DF_AllDonors')):
  return 'Exact archived item mosaic; source per item, separate characters; not current full basket'
 if k.startswith('V33_R_'):return 'One-slot lab control; remaining MP_S_M7 assumptions'
 if k.startswith(('V33_W','V33_XA','V33_DF')):return 'One or more whole donor item(s) verified; other slots independently unresolved'
 return 'Model only; explore capped attainable templates; no whole-item or market claim'
def mk(r):
 k=r['id'];loc,m=man[k];z=r['pools']['drained'];base=m.get('base','V33_D_Original' if k.startswith('V33_D_') else 'V33_B0')
 return dict(id=k,source=loc,comparison_baseline=base,native_active=r['active'],native_tooltip=r['nativeTooltip'],model_active=r['light'],deltaPct_vs_MP_S_M7=(r['light']/814859.101513-1)*100,one_ignite=r['light']*r['duration'],after_1s=r['light']*min(1,r['duration']),after_3s=r['light']*min(3,r['duration']),duration=r['duration'],radiance_radius=r['radius'],speed_pct=(r['move']-1)*100,life=r['life'],ehp=r['ehp'],regen=r['regen'],dry_phys=z['Physical'],dry_fire=z['Fire'],dry_cold=z['Cold'],dry_light=z['Lightning'],dry_chaos=z['Chaos'],resists='/'.join(map(str,r['resists'])),str_dex_int='/'.join(map(str,r['attributes'])),requirements='/'.join(map(str,r['required'])),spirit=r['spirit'],points=r['points'],paid_asc=r['asc'],runeguard='|'.join(r['illegal']) if r['illegal'] else 'PASS',min_protect_numeric=gate(r),model_750k_with_protect=gate(r) and r['light']>=750000,observational_status=legal(k),whole_market_price='UNKNOWN',live='UNMEASURED')
table=[mk(v) for _,v in sorted(rows.items())]
if not table:raise RuntimeError('No native trace found')
with (P/'Native_Alternatives.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=table[0]);w.writeheader();w.writerows(table)
(P/'Raw_Native_Alternatives.ndjson').write_text(''.join(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n' for _,r in sorted(rows.items())))
descriptions={
 'V33_P_0V_Glove':'Без Voices, Ferocity, Lightless и катализаторов обычных jewels. Ванд 6 Greater. Защитные пороги выполнены расчётно; редкий исходный Cloak +5% PDR и оставшиеся дорогие позиции не покупать без доказательств.',
 'V33_D_B29':'Полный альтернативный набор точных исторических доноров, не защищённый Deep. Не считать его ценой комплекта или рекомендацией для сложного эндгейма.',
 'V33_D_Original':'Целиком известная прежняя сборка из опубликованных доноров; разные персонажи, не обещание продажи.',
 'V33_D_MEK6P':'Целиком наблюдавшиеся предметы из нескольких исторических сборок. Ванд с 6 Perfect имеет лишние projectiles, не Ward. Амулет настоящий +6 с Chakra, 126 self-hit. Сравни защиту; это не Deep.',
 'V33_D_Ganja6':'Несколько исторических точных доноров. Ванд: 6 Greater и +300 Ward. Защита ниже Deep, не преждевременный переход к сложному контенту.',
 'V33_D_Kall5':'Несколько исторических точных доноров; ванд с 5 Perfect и +300 Ward. Это модель сравнения без предположения о шестом сокете.',
 'V33_XA_6G_2V_CA6_Hard':'Целиком зафиксированные исторические ванд, нагрудник и амулет. Убраны два спорных гнезда, три очка слабого огня перенесены в защиту. Остальные точные редкие предметы ещё HOLD.',
 'V33_XA_6P_2V_CA6_Hard':'Целиком зафиксированные исторические ванд, нагрудник и амулет. У ванда 6 Perfect, не +300 Ward; у нагрудника 61% и нет +5% PDR. Остальные спорные предметы HOLD.',
}
final=[]
for k in arg.finals:
 assert k in rows,k;r=rows[k];labels=mk(r);assert not labels['observational_status'].startswith('NEGATIVE'),k
 loc,m=man[k]; source=W/loc/(k+'.xml');x=E.parse(source).getroot()
 extra=descriptions.get(k,'Независимая экспериментальная ветка: меняй сообща указанные детали, не переставляй одну по неучтённому недокапу.')
 text=('^x55C2FF'+k+'^7 | исследовательский вариант\n'+extra+'\n'+f'^xFFCA56Урон^7 {r["light"]:,.0f} MODEL / {r["active"]:,.0f} NATIVE · радиус {r["radius"]:.1f} м; {r["duration"]:.3f} с; это не устойчивый игровой DPS.\n'+f'^x7EDE91Защита^7 {r["pools"]["drained"]["Physical"]} сухой Phys, {r["ehp"]:,.0f} EHP, {r["regen"]:.1f} HP/с; {"/".join(map(str,r["resists"]))}.\n'+f'^xFFCA56Проверка^7 STR/DEX/INT {r["attributes"]} при {r["required"]}, Spirit свободен {r["spirit"]}. Полная цена неизвестна. Перед покупкой сравни именно эти значения с текущим живым комплектом.\n'+'^x55C2FFНавыки^7 Radiance от Radiant Grief; '+ ' → '.join(r['applied'])+'. Условия Pinnacle83 / -60 / 0 Wither, без внешних debuffs и временных защит. Не меняй кампанийный пресет; выбери эту модель отдельно.')
 x.find('Notes').text=text
 b=E.tostring(x,encoding='utf-8',xml_declaration=True);(F/'PoB'/(k+'.xml')).write_bytes(b);code=base64.urlsafe_b64encode(zlib.compress(b,9));assert zlib.decompress(base64.urlsafe_b64decode(code))==b;(F/'Codes'/(k+'.pob.txt')).write_bytes(code+b'\n')
 final.append(dict(id=k,xml_sha256=digest(b),code_sha256=digest(code+b'\n'),status=labels['observational_status'],numerical_protection=labels['min_protect_numeric']))
(P/'Finalists_Precheck.json').write_text(json.dumps(final,ensure_ascii=False,indent=2))
print(json.dumps({'finished':len(rows),'generated':len(man),'numerically_protected':sum(gate(q) for q in rows.values()),'numerically_protected_750k':sum(gate(q) and q['light']>=750000 for q in rows.values()),'finalists':[f['id'] for f in final]},ensure_ascii=False))
