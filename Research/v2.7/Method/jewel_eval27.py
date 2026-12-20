#!/usr/bin/env python3
"""Offline current Basic/Time-Lost jewel triage; diagnostic models never claim game-proc rates."""
from __future__ import annotations
import argparse,csv,json,math,operator,re,sys
from collections import Counter
from pathlib import Path
NUM=r'[+-]?\d+(?:\.\d+)?'
HEADER=re.compile(r'^(Item Class:|Rarity:|Item Level:|Level:|Radius:|Quality:|Requirements:|Requires Level|Sockets:|Limited to:|Note:|Unidentified|--------)',re.I)
RULES=[
 (r'increased (Fire|Elemental|Global) Damage$','damage_inc','formation','Pre-conversion Fire/Elemental/general damage; remains useful on Blackflame; not Chaos damage taken.'),
 (r'increased Damage$','damage_inc','formation','Generic damage; tested on the selected Radiance.'),
 (r'increased (Ignite Magnitude|Magnitude of (?:Damaging )?Ailments you inflict)$','ignite_mag','formation','Increases the formed Ignite; applies to Fire and Chaos-via-Blackflame.'),
 (r'increased Flammability Magnitude$','flammability','application','Only supports application in selected controls; it is not magnitude of the Ignite or measured pulse probability. Other fire-hit sources can benefit.'),
 (r'increased Magnitude of Bleeding you inflict$','bleed','auxiliary_only','Only where another skill can inflict Bleeding; zero on Radiance.'),
 (r'increased Critical Damage Bonus$','crit','auxiliary_only','Only applicable critical hits. Radiance has no native crit; may benefit e.g. an actual auxiliary crit hit.'),
 (r'increased (?:Ignite Duration|Duration of Ignite, Shock and Chill on Enemies|Duration of Damaging Ailments on Enemies)$','duration','timing','Application window, not automatic active DPS. Compare one Ignite and real intervals.'),
 (r'(?:Damaging Ailments deal damage|Ignites you inflict deal Damage) .*faster$','faster','timing','Compresses a single Ignite into less time. Quantify full application before ranking.'),
 (r'(?:to maximum Life|increased maximum Life|Life Regeneration|Regenerate|to Maximum Fire Resistance|to all Maximum Elemental Resistances|to (?:Fire|Cold|Lightning|Chaos) Resistance|increased Armour|to Armour)','defence','defence','Only real capped/uncapped PoB & empty-pool tests can value the exact defence contribution.'),
 (r'increased Light Radius$','light','model_only','Externally corrected Radiance area and magnitude; not a native DPS estimate. Verify this base/affix actually exists.'),
 (r'increased Chaos Damage$','chaos','do_not_credit','No native pure Radiance gain in tested Blackflame or Fire cases; auxiliary Chaos skills could benefit.'),
 (r'increased Damage over Time$','dot','do_not_credit','Does not improve native Radiance in v2.6 axis; may help other supported DoT.'),
 (r'Damage Penetrates .*Fire Resistance','penetration','auxiliary_only','Do not credit for Ignite; applies to supported hit mechanics only.'),
 (r'(?:Socket|[Ii]ncreased Effect of (?:Prefixes|Suffixes)|Small Passive Skills|Notable Passive Skills|(?:increased|reduced) Effect of (?:Small|Notable) Passive)','context','native_required','Depends on slot/origin/current values and exact allocated passives. Never add full radius geometry as if all nodes were paid.'),
]
RULES=[(re.compile(p,re.I),*r) for p,*r in RULES]
def pool_read(path,base):
 def compile_stat(stat):
  spans=[]
  def rng(m):
   spans.append((float(m[1]),float(m[2])))
   return r'([+-]?\d+(?:\.\d+)?)'
  p=re.split(r'(\((?:-?\d+(?:\.\d+)?)-(?:-?\d+(?:\.\d+)?)\))',stat.strip())
  expr=''.join(rng(re.match(r'\((-?\d+(?:\.\d+)?)-(-?\d+(?:\.\d+)?)\)',q)) if q.startswith('(') and re.fullmatch(r'\(-?\d+(?:\.\d+)?--?\d+(?:\.\d+)?\)',q) else re.escape(q) for q in p)
  return re.compile('^'+expr+'$',re.I),spans
 rows=[]
 with path.open(newline='',encoding='utf-8-sig') as f:
  for r in csv.DictReader(f):
   if r['base']!=base or r['availability'] not in {'natural_positive_weight','corruption','desecration','craft_only','bloodmarked_if_eligible'}:continue
   for line in r['stats'].split(' | '):
    if line:rows.append((r,compile_stat(line)))
 return rows
def clean(line):
 line=line.strip()
 flags=set(re.findall(r'\{([^{}]+)\}',line))
 for tag in re.findall(r'\s\((implicit|fractured|crafted|desecrated|mutated|enchant)\)$',line,re.I):flags.add(tag.lower())
 line=re.sub(r'\{[^{}]+\}','',line).strip()
 line=re.sub(r'\s\((implicit|fractured|crafted|desecrated|mutated|enchant)\)$','',line,flags=re.I)
 return line,flags
def analyse(value,pool,cal,stage,points,threshold):
 lines=value.splitlines(); base=next((l.strip() for l in lines if re.fullmatch(r'(?:Time-Lost )?(?:Ruby|Emerald|Sapphire|Diamond)',l.strip(),re.I)),None)
 if base is None:raise ValueError('Unrecognized Basic/Time-Lost jewel base. Copy advanced item text or one supported base line.')
 base=base.lower().title().replace('Time-Lost','Time-Lost'); ill=next((int(m[1]) for l in lines if (m:=re.match(r'Item Level:\s*(\d+)',l,re.I))),None)
 name=next((lines[i-1].strip() for i,l in enumerate(lines) if l.strip().lower()==base.lower() and i>0 and not HEADER.match(lines[i-1])),None)
 is_corrupted=any(x.strip().casefold()=='corrupted' for x in lines)
 text=[l for i,l in enumerate(lines) if l.strip() and l.strip().lower() not in {base.lower(),(name or '').lower(),'corrupted','mirrored','sanctified','split','unmodifiable'} and not HEADER.match(l.strip())]
 db=pool_read(pool,base); sums=Counter();detailed=[]; sides=Counter(); groups=Counter(); unique=set()
 for raw in text:
  l,flags=clean(raw)
  ids=[]
  for r,(p,spans) in db:
   mm=p.fullmatch(l)
   if mm:
    inrange=all(a<=float(z)<=b for (a,b),z in zip(spans,mm.groups()))
    ids.append((r,inrange and (ill is None or int(r['ilvl'] or 0)<=ill)))
  if ids:
   # Distinguish explicitly labeled corruption; never silently reclassify crafted/implicit as ordinary.
   if 'crafted' in flags: ids=[v for v in ids if v[0]['availability']=='craft_only'] or ids
   elif 'implicit' in flags:ids=[v for v in ids if v[0]['availability']=='corruption'] or ids
   else:ids.sort(key=lambda v:(not v[1],v[0]['availability']!='natural_positive_weight'))
  r=ids[0][0] if ids else None
  option='range_or_ilvl_unverified'
  if ids:
   option=r['availability'] if ids[0][1] else 'scaled_or_out_of_range'
   if r['affix_type'] in ('Prefix','Suffix') and r['id'] not in unique and option!='corruption':
    sides[r['affix_type']]+=1
    if r['group']:groups[r['group']]+=1
    unique.add(r['id'])
  else:option='not_in_selected_pool'
  q=next((a[1:] for a in RULES if a[0].search(l)),('unknown','manual','No effect credited without source, context or native test.'))
  if l.startswith(('Small Passive Skills','Notable Passive Skills')):q=('context','native_required','Count eligible paid passive nodes; do not extrapolate to all nodes inside the radius.')
  n=re.search(NUM,l)
  if n and q[0] in ('damage_inc','ignite_mag','flammability') and option!='not_in_selected_pool' and not base.startswith('Time-Lost'):
   sums[q[0]]+=float(n[0])
  detailed.append(dict(raw=l,id=r['id'] if r else None,phase=q[1],scope=q[2],pool_status=option,side=r['affix_type'] if r else None))
 if not detailed:raise ValueError('No modifiers found; paste complete jewel text.')
 c=cal[stage]
 # Pair of native local ratios; same additive bucket first, independent magnitude after.
 gain=(1+sums['damage_inc']*c['damage_pct_per_stat']/100)*(1+sums['ignite_mag']*c['magnitude_pct_per_stat']/100)-1
 dpspct=100*gain
 max_by_dps=math.floor(max(0,dpspct)/threshold) if threshold and threshold>0 else None
 bracket=('already allocated: try swapping against actually installed jewel' if points==0 else
          'prefer the existing path unless its intermediate passives clearly earn their points')
 if max_by_dps is not None and points is not None and points>max_by_dps: bracket='does not clear the specified damage-per-point comparator by itself'
 useful=any(t['phase'] in ('formation','timing','defence','application','model_only') and t['pool_status']!='not_in_selected_pool' for t in detailed)
 verdict=('сохранить; проверить в уже доступном слоте' if useful and (points is None or points<=4) else 'сохранить запасным; не открывать длинный маршрут только ради этого предмета' if useful else 'заменить для Radiance; цена продажи не установлена')
 return dict(name_private=name,base=base,corrupted=is_corrupted,attr_lines=detailed,prefixes=sides['Prefix'],suffixes=sides['Suffix'],possible_excess_or_group_collision=(max(sides.values(),default=0)>2 or max(groups.values(),default=0)>1),mechanics=sums,
   stage_reference=stage,native_active_additive_delta_pct=round(dpspct,4),native_active_additive_estimate=round(c['native_base']*(1+gain),2),flammability_stat_added=sums['flammability'],
   model_scope='Additive estimate to named archived reference under same native condition, not an exact jewel substitution or real Ignite cadence. No market estimate. Assumes values are already the copied effective stats.',
   route_points=points,minimum_proven_benchmark_pct_per_point=threshold,optimistic_max_points_before_route_benefits=max_by_dps,
   route_decision=bracket,decision_ru=verdict,campaign_ru='Сравнить с доступным узлом и не тратиться на неподтверждённый апгрейд.',
   endgame_ru='Проверить атрибуты, капы, истощённый max hit и нативное фактическое замещение; неизвестные строки не оцениваются.',
   cheap_upgrade_ru='Искать второй полезный мод (Fire/Elemental и Ignite/общая Magnitude). Не портить хороший предмет случайной перековкой без цены и запаса.')
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('item',nargs='?',help='File with copied jewel text; stdin if omitted');p.add_argument('--pool',type=Path,required=True);p.add_argument('--calibration',type=Path,required=True);p.add_argument('--stage',default='G000');p.add_argument('--points',type=int);p.add_argument('--comparison-pct-per-point',type=float);a=p.parse_args()
 if a.points is not None and a.points<0 or a.comparison_pct_per_point is not None and a.comparison_pct_per_point<=0:p.error('positive comparison, nonnegative route cost required')
 try:r=analyse(Path(a.item).read_text(encoding='utf-8-sig') if a.item else sys.stdin.read(),a.pool,json.loads(a.calibration.read_text()),a.stage,a.points,a.comparison_pct_per_point)
 except (ValueError,KeyError,FileNotFoundError) as e:p.error(str(e))
 print(json.dumps(r,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
