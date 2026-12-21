"""Create private corrected guides from the owner's byte-pinned Adaptive baseline. No network."""
import argparse, base64, csv, hashlib, io, json, re, shutil, sys, zipfile, zlib
from pathlib import Path, PurePosixPath as PP
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape

BASE='762318f7a346c2fab68d5732e7b2ae4ab57568a16ff3bf03cddb80c7ceb3c1a3'
SPECIAL={
'SolarOrb':('Weapon1','Solar Orb','от The Searing Touch; при снятии посоха исчезает'),
'PlayerDefault1HMace':('Weapon1','Mace Strike','базовая атака оружия'),
'ShieldBlock':('Offhand1','Raise Shield','действие экипированного щита'),
'FlameEffigy':('Weapon1','Burning Effigy','предоставляется соответствующим оружием'),
'SummonSpiritOfNgamahu':(None,'Spirits of Ngamahu','из соответствующего восхождения, не отдельный камень'),
'AscendancyManifestWeapon':(None,'Manifest Weapon','эффект восхождения'),
'AscendancyFireSpellOnHit':(None,'Fire Spell on Melee Hit','реактивный эффект восхождения'),
'TheStarsAnswer':(None,'The Stars Answer','только вместе с источником из этого комплекта'),
}
def h(x):return hashlib.sha256(x).hexdigest()
def write(path, content):path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(content)
def dump(x):return (json.dumps(x,indent=2,ensure_ascii=False)+'\n').encode()
def csvout(path,rows): 
 with path.open('w',encoding='utf-8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def rd(rows):return list(csv.DictReader(io.StringIO(rows.decode('utf-8-sig'))))
def stripnotes(raw):return re.sub(b'<Notes>.*?</Notes>', b'<Notes />',raw,flags=re.S)
def unwrap(code):return zlib.decompress(base64.urlsafe_b64decode(code.strip()+b'==='))
def wrapper(raw):return base64.urlsafe_b64encode(zlib.compress(raw,9)).rstrip(b'=')+b'\n'
def levelmap(notes):
 m=re.findall(r'Уровни PoB: (.*?)\. Это не фактические',notes)
 if not m:raise ValueError('Missing pinned effective-level readback')
 return {name.strip():int(num) for name,num in re.findall(r'([^;]+?) L(\d+)(?:;|$)',m[-1])}
def gen(src, out):
 assert h(src.read_bytes())==BASE, 'Wrong Adaptive archive'
 root=out/'Adaptive_Progression';flat=out/'Planner_Install';flat.mkdir(parents=True,exist_ok=True)
 manifest=[];proof=[];changes=[];mk=lambda name: root/name
 with zipfile.ZipFile(src) as z:
  assert z.testzip() is None
  readback={r['id']:r for r in rd(z.read('07_Transition_Guides/Final_Readback.csv'))}
  acc=json.loads(z.read('07_Transition_Guides/Acceptance.json')); assert (acc['stage_files'],acc['all_checks_pass'],len(acc['checks']))==(45,True,10)
  for fn in sorted(z.namelist()):
   if fn.endswith('.xml'):
    sid=PP(fn).stem;pa=fn[:-4]; raw=z.read(fn);original=ET.fromstring(raw);r=readback[sid]
    assert r['sha256']==h(raw) and unwrap(z.read(pa+'.pob.txt'))==raw
    bp=json.loads(z.read(pa+'.build')); old=original.findtext('Notes');assert bp['description'].strip()==old.strip()
    lv=int(r['level']); levels=levelmap(old); notes=old
    diff=[]
    def mark(m):
     skill,base=m.groups(); eff=levels.get(skill)
     if eff is None or int(base)==eff:return m.group(0)
     diff.append('%s: %s→%s'%(skill,base,eff))
     detail='номинал на предмете' if skill=='Radiance' else 'базовый камень'
     return '• %s L%d по расчёту (%s L%s):'%(skill,eff,detail,base)
    notes=re.sub(r'^• (Radiance|Time of Need|Withering Presence) L(\d+):',mark,notes,flags=re.M)
    notes=notes.replace('уровень см. при фактических атрибутах','эффективный уровень указан для этого пресета; сверь с карточкой умения своего персонажа')
    if 'Solar Orb' in levels:
     notes=notes.replace('• Solar Orb: только от экипированного','• Solar Orb L%d по расчёту: только от экипированного'%levels['Solar Orb'])
    # Select just the primary entries for acquirable actual cut skills. Keep all granted skill information outside the gem-cut UI.
    clean=[]; grants=[]
    for skill in bp.get('skills',[]):
     ident=skill if isinstance(skill,str) else skill['id']; tag=ident.rsplit('SkillGem',1)[-1]
     if tag not in SPECIAL:clean.append(skill);continue
     slot,display,why=SPECIAL[tag]; eff=levels.get(display)
     text=display+(' L%d'%eff if eff else '')+': '+why+'. Отдельный Uncut для этого источника не трать.'
     sups=skill.get('support_skills',[]) if isinstance(skill,dict) else []
     add=[s['additional_text'] for s in sups if isinstance(s,dict) and s.get('additional_text')]
     if add:text+=' Приоритет поддержек: '+' → '.join(add)+'.'
     grants.append(text)
     where=next((s for s in bp.get('inventory_slots',[]) if s.get('inventory_id')==slot),None)
     if where is not None:where['additional_text']=where.get('additional_text','').rstrip()+'\n'+text
    bp['skills']=clean
    if 'Radiance' in levels:
     slot=next((s for s in bp.get('inventory_slots',[]) if s.get('inventory_id')=='Helm1'),None)
     if slot is not None:
      slot['additional_text']=slot.get('additional_text','').rstrip()+'\nRadiance L%d в расчёте этого пресета: от Radiant Grief. Не вырезай камень; используй только реально открытые гнёзда предметного навыка.'%levels['Radiance']
    if lv<16:hint='Не перестраивайся под Radiance до L16 и до получения шлема. Если первого Uncut ещё нет, начни обычным ударом молота и уже доступным навыком, а отсутствующую поддержку пока пропусти.'
    elif lv<=30:hint='Переход на Radiant Grief зависит от экипированного шлема, а не от цифры в имени пресета. Для второго тридцатиспиритного эффекта нужны фактические 60 Spirit; при 30 оставь один.'
    elif lv<=45:hint='Акт III, только если награды ещё не получены: в Sandswept Marsh у Orok Campfire корзина даёт Lesser Jeweller’s Orb. Lesser задаёт три слота одному выбранному носителю с меньшим числом слотов. Для босса можно выбрать обычный Ember Fusillade; для автоурона GGG разрешает использовать сферу и на самом Radiant Grief для его Radiance, если текущее состояние предмета и интерфейс позволяют. Это не Uncut, не четвёртая поддержка и не гнездо руны шлема; не засчитывай сферу сразу обоим навыкам. Если носитель уже имеет три слота, сохрани сферу. В 1.0.0c при переделке (reshape) обычного навыка улучшенные слоты сбрасываются до двух: не переделывай прокачанный Ember ради экономии. Совпадение уровня с пресетом не подтверждает оплату Trial, использование награды Spirit или завершение акта.'
    elif lv<=65:hint='Если в Акте IV ещё не взята награда Isle of Kin: The Blind Beast → Blank Greater Rune → Dannig в Kingsmarch. Выбор Greater Desert имеет смысл на подходящем кастерском оружии, если есть свободное или менее полезное гнездо; не заменяй ценную руну вслепую. Это +16% урона как дополнительный Fire по тексту руны, не +16% конечного DPS. Для карт проверь фактическое завершение кампании, сопротивления после штрафов и требуемые INT/Spirit.'
    else:hint='Если переходишь с посоха на щит, сравни одновременно оба предмета: исчезнут Solar Orb и spread посоха; прибавка EHP сама по себе не гарантирует лучшую зачистку. Оставь прежние предметы для обратного перехода. Комплекты H117/R7/Deep открывай по фактическому снаряжению и требованиям, не по L100 и не по чужой цене.'
    if '-Deep-Mageblood' in sid or '-Deep-Refined-Long' in sid:
     hint+=' ОСОБЫЙ ИМПОРТ DEEP: Planner описывает дерево, но не экипирует Voices и самоцветы. При пробном импорте PoB без соответствующего комплекта пропущены четыре контекстных Sinister Jewel Socket: #62152, #26178, #23960, #39087. В независимом нативном контроле Dev после загрузки своего полностью экипированного XML этот же Planner вернул все четыре, без неизвестных или пропущенных узлов. Это не тест клиента и не выдача самоцветов. Не ищи обходной путь за обычные очки. Для полного дерева, экипировки, четырёх гнёзд и расчёта открой одноимённый XML/PoB-код; наличие соответствующего экземпляра и число гнёзд в игре проверь отдельно. Это не подтверждение рыночной доступности четырёхгнёздного Voices.'
    section='\n\nMASTER PLAN 1.0 · ориентир на этом этапе\n'+hint
    if grants:section+='\nПредметные, встроенные или выданные восхождением действия (не список для окна Uncut):\n'+'\n'.join('• '+t for t in grants)
    notes=notes.rstrip()+section+'\n'
    newraw=re.sub(b'<Notes>.*?</Notes>',lambda _:b'<Notes>'+escape(notes).encode()+b'</Notes>',raw,count=1,flags=re.S)
    assert stripnotes(newraw)==stripnotes(raw) and ET.fromstring(newraw).findtext('Notes')==notes
    bp['description']=notes;bp['name']=sid.replace('Kitava-Adaptive','Kitava MP1'); planner=dump(bp);newcode=wrapper(newraw)
    assert unwrap(newcode)==newraw and json.loads(planner)['description']==ET.fromstring(unwrap(newcode)).findtext('Notes')
    write(mk(fn),newraw);write(mk(pa+'.build'),planner);write(mk(pa+'.pob.txt'),newcode)
    filename=sid.replace('Kitava-Adaptive','Kitava-MP1')+'.build';write(flat/filename,planner)
    manifest.append({'filename':filename,'sha256':h(planner),'level':lv,'branch':fn.split('/')[0],'name':bp['name']})
    proof.append(dict(profile=sid,level=lv,nominal_effective_corrections='; '.join(diff),granted_entries_relocated=len(grants),baseline_xml_sha256=h(raw),practical_xml_sha256=h(newraw),computation_bytes_identical=stripnotes(newraw)==stripnotes(raw),import_exact=unwrap(newcode)==newraw,planner_notes_exact=json.loads(planner)['description']==notes,recorded_native_pin=acc['dual_engine_provenance']['stable'],recorded_dev_pin=acc['dual_engine_provenance']['dev']))
   elif fn.endswith(('.pob.txt','.build')) or fn.endswith('/'):continue
   elif fn.startswith(('05_Equipment_Milestones/','07_Transition_Guides/')) or fn in ('START_RU.md','REPORT_RU.md','Publication.md'):
    write(mk(fn),z.read(fn)) # historical checks in original + fresh proof overlay below
  assert len(proof)==45 and len({x['filename'].casefold() for x in manifest})==45 and len({x['sha256'] for x in manifest})==45
 csvout(flat/'MANIFEST.csv',manifest);csvout(mk('PROOF_MP1.csv'),proof)
 copy=Path(__file__).with_name('install_planner.py');shutil.copyfile(copy,out/'install_planner.py')
 print(json.dumps({'stages':len(proof),'changed_label_profiles':sum(bool(x['nominal_effective_corrections']) for x in proof),'relocated':sum(x['granted_entries_relocated'] for x in proof),'readback':len(proof),'flat':len(manifest)}))
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('baseline',type=Path);p.add_argument('out',type=Path);a=p.parse_args();gen(a.baseline,a.out)
