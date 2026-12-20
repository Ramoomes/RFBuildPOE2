#!/usr/bin/env python3
from pathlib import Path
from xml.etree import ElementTree as X
from automation23 import group,save,geminfo
root=Path(__file__).resolve().parent
g=geminfo(root.parent/'primary/engine')
g['Unleash'].update(gemId='Metadata/Items/Gems/SupportGemUnleash',skillId='SupportUnleashPlayer',variantId='UnleashSupport')
for b in ('E0027','Y005_Long','Y005_Burst'):
 for t in (5,10):
  for algo in ('standard','power'):
    r=X.parse(root/'Automation_Replay'/f'BOSS_{b}_Firestorm.xml').getroot()
    sk=r.find('Skills/SkillSet'); sk.remove(next(x for x in sk if x[0].get('nameSpec')=='Firestorm'))
    sup=('Controlled Destruction','Elemental Focus','Rapid Casting II','Efficiency II','Fire Mastery') if algo=='standard' else ('Controlled Destruction','Elemental Focus','Considered Casting','Efficiency II','Fire Mastery')
    group(r,g,'Flameblast',sup); gs=sk[-1][0];gs.set('skillStageCount',str(t));gs.set('skillStageCountCalcs',str(t))
    save(r,root/'Automation_Replay',f'BOSS_{b}_Flameblast_s{t}_{algo}')
 r=X.parse(root/'Automation_Replay'/f'BOSS_{b}_EmberFusillade.xml').getroot()
 grp=next(x for x in r.findall('Skills/SkillSet/Skill') if x[0].get('nameSpec')=='Ember Fusillade')
 s=grp.find('Gem[@nameSpec="Considered Casting"]');grp.remove(s);X.SubElement(grp,'Gem',dict(g['Unleash']))
 save(r,root/'Automation_Replay',f'BOSS_{b}_EmberUnleash')
