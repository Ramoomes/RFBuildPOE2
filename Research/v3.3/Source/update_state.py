import argparse, csv, json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('repo',type=Path);p.add_argument('point',type=Path)
a=p.parse_args(); r=a.repo; out=r/'Research'/'MasterPlan'; x=json.loads(a.point.read_text())
def add_row(filename, values):
    f=out/filename
    with f.open(newline='') as q:
        reader=csv.DictReader(q);columns=reader.fieldnames; rows=list(reader)
    key=columns[0]; assert values[key] not in {i[key] for i in rows}
    with f.open('a',newline='') as q:csv.DictWriter(q,fieldnames=columns,lineterminator='\n').writerow(values)
st=json.loads((out/'STATE.json').read_text())
st.update(execution_status='PARTIALLY_BLOCKED',last_verified_commit='ab8ff01c73e83d79bc832d05a441ef162c7075cd',
    current_checkpoint='v3.3: '+x['checkpoint'],
    next_action='Использовать альтернативы и лестницу v3.3. Возвращаться к HOLD только при новых доказательствах; см. CHECKPOINT, BLOCKERS и отчёт.',
    blocked=['Инженерный критерий №2: полный защищённый комплект с одновременным доказательством предметов не установлен.',
             'MARKET: точная текущая цена готового комплекта отсутствует.', 'LIVE: частота применения, игра и Planner в клиенте не проверялись.'],
    report='../v3.3/REPORT.md', delivery_receipt='RELEASE_RECEIPT.md')
st['outcome_gates'].update(full_gear='HOLD for the protected whole set; exact historical donor alternative verified with compromises',
    protected_750k_model='v3.2 baseline passes numbers only; no new fully evidenced ≥750k build',
    protected_1M_model='UNMET; no warranted new architecture sweep',verified_practical=45,verified_research=x['new_triples'])
(out/'STATE.json').write_text(json.dumps(st,indent=2,ensure_ascii=False)+'\n')
for i, (status, name, depends, evidence, next_) in enumerate([
    ('PASSED','Базовая ревизия и точные источники предметов','','../v3.3/Gear; ../v3.3/Jewels','Не переносить несовместимые роллы.'),
    ('PASSED','Измеренные замены, whole-item вариант и отдельный числовой защищённый вариант','V33-01','../v3.3/REPORT.md; ../v3.3/Builds','Использовать только по назначению.'),
    ('PASSED','Лестница и цены материалов с полной ценой HOLD','V33-02','../v3.3/Economy','Пересчитывать только при новых ценах.'),
    ('PASSED','Побайтное сохранение 45 Adaptive и установочного набора','','../v3.3/Progression','Эталон Human Edition не найден; не менять представление вслепую.'),
    ('BLOCKED','Новый подтверждённый защищённый 1M','V33-02','../v3.3/REPORT.md','Не повторять прежнюю сетку без новых входов.'),
    ('PASSED','Независимые проверки и офлайн-импорт трёх форматов','V33-01;V33-02;V33-03;V33-04','../v3.3/Proof','Клиент отдельно.'),
    ('REVIEW','Сборка и сверка результата v3.3','V33-06','RELEASE_RECEIPT.md','Проверить Git и обратное чтение из Библиотеки.')],1):
    add_row('TASKS.csv',dict(id=f'V33-0{i}',parent='1.0',priority='high',owner='Dot',reviewer='Внутренняя независимая проверка',depends_on=depends,status=status,acceptance=name,evidence=evidence,attempts='1',last_delta='v3.3',blocker='См. BLOCKERS.md' if status=='BLOCKED' else '',next_action=next_))
for key,result,scope,link in [
    ('V33-DONOR',x['donor'],'точный архивный донорский комплект, не рынок и не защищённая цель','../v3.3/Proof/Historical_Donor_Replay.json'),
    ('V33-PROTECT',x['protected'],'числовая защита; точная полная экипировка HOLD','../v3.3/REPORT.md'),
    ('V33-ADAPT','45','Практический комплект совпадает побайтно','../v3.3/Progression/Planner_Preservation_Audit.json')]:
    add_row('EVIDENCE.csv',dict(test_id=key,task_id='V33-04' if key.endswith('ADAPT') else 'V33-02',patch='1.0.0c',pob_commit='fe64d19 / 4ca8cb2',profile=key,comparison='v3.3',scope=scope,evidence_type='STATIC' if key.endswith('ADAPT') else 'MODEL',metric='profiles' if key.endswith('ADAPT') else 'active',new=result,source='v3.3',artifact=link,review_status='PASS within stated scope'))
