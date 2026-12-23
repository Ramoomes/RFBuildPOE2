#!/usr/bin/env python3
"""Additive legality gates, pinned 1.0.x. Import the v2.8 coverage engine.
Do not use a crafted item's PASS as live item existence or market availability.
"""
import re
import sys
from pathlib import Path

try:
    import item_legality28 as v28
except ImportError: # normal repository installation when all release dirs are kept
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'v2.8'/'Legality'))
    import item_legality28 as v28

OLD_ITEM=v28.audit_item
OLD_BUILD=v28.audit_build
OFFICIAL_SUN='https://pathofexile2.com/community/post/683/comment/1569'
DATA_SUN='https://poe2db.tw/us/Sunsplinter'

def sunsplinter(d):
    """All 18 legal combinations, not PoB's single default variant selection."""
    if d.get('title')!='Sunsplinter' or d.get('base')!='Array Buckler' or d.get('corrupted'):
        return False
    lines=[v28.norm(x['line']) for x in v28.filtered_lines(d)]
    if len(lines)!=7:return False
    evasion=[re.fullmatch(r'(\d+)% increased evasion rating',x) for x in lines]
    if sum(bool(x) and 100<=int(x[1])<=300 for x in evasion)!=1:return False
    def group(pattern):
        matches=[m for x in lines if (m:=re.fullmatch(pattern,x))]
        if len(matches)!=3 or {m[2] for m in matches}!={'fire','cold','lightning'}:return ()
        return tuple(sorted(int(m[1]) for m in matches))
    if group(r'\+(\d+) to level of all (fire|cold|lightning) skills')!=(1,1,2):return False
    if group(r'\+(\d+)% to maximum (fire|cold|lightning) resistance')!=(1,2,3):return False
    return any(v28.norm(z['line'])=='grants skill: parry' for z in d.get('implicit',[]))

def has_claimed_socket_stacking(text):
    return '\'s Triumph' in text or re.search(r'(?i)additional (jewel|augment) socket',text)

def audit_item(text,d,cat):
    row=OLD_ITEM(text,d,cat)
    if not d or d.get('error') or not d.get('base'):return row
    issues=row['issues']
    if sunsplinter(d):issues[:]=[i for i in issues if i['rule']!='noncurrent-unique']
    txt=[x.strip() for x in text.splitlines() if x.strip()]
    named=[x.split(':',1)[1].strip() for x in txt if x.startswith('Rune:') and not x.endswith(': None')]
    keys=v28.asdict(d.get('maxRunes'))
    if d.get('title')=="Runeseeker's Call":
        prohibited=[x for x in named if ('soul core' in x.casefold() or 'idol' in x.casefold() or x in ('Tecrod’s Gaze',"Tecrod's Gaze",'Emergent Possibility'))]
        if prohibited:
            issues.append(v28.record_issue('ILLEGAL','runeseeker-rune-only','Unique forbids non-rune augments',augments=prohibited))
        n=(int(d.get('sockets',0) or 0))
        if n>6 or (n>5 and not d.get('corrupted') and not any(s in txt for s in ('Corrupted','Twice Corrupted'))):
            issues.append(v28.record_issue('ILLEGAL','runeseeker-socket-upper-bound','Five normally; sixth requires proven corruption, never more than six in this model',slots=n))
    if any(k.startswith('Quality:') for k in txt) and d.get('type') in ('Body Armour','Boots','Helmet','Gloves','Shield'):
        m=next((re.fullmatch(r'Quality:\s*\+?(\d+)%?',k) for k in txt if k.startswith('Quality:')),None)
        if m and int(m[1])>20:
            issues.append(v28.record_issue('UNVERIFIED','equipment-quality-over-ordinary','Above ordinary 20% armour quality; require explicit special source',quality=int(m[1])))
    if not named and any('rune' in v28.tag_from(x) for x in txt) and not d.get('runes'):
        issues.append(v28.record_issue('UNVERIFIED','unattributed-rune-modifier','Active rune effect not tied to either a declared or PoB-resolved augment'))
    if d.get('rarity')=='NORMAL' and d.get('type')=='Body Armour' and v28.filtered_lines(d):
        issues.append(v28.record_issue('UNVERIFIED','normal-body-explicit-source','A Normal body requires an identified base/implicit or augmentation source, not a rare explicit affix'))
    row['state']=v28.is_issue(issues)
    return row

def audit_build(row,spec,itset,skillset,results,dnative,stages=None):
    checked=OLD_BUILD(row,spec,itset,skillset,results,dnative,stages)
    if row.get('error'):return checked
    path=v28.PATH_INSPECT.get(row.get('path'))
    if path and spec is not None:
        r=v28.ET.parse(path).getroot()
        matches=[s for s in r.findall('./Config/ConfigSet') if s.get('title')==spec.get('title')]
        nodes=matches or (r.findall('./Config') if len(r.findall('./Tree/Spec'))==1 else ())
        for n in nodes:
            for z in n.iter():
                tag=z.tag.casefold()
                if 'custom' in tag and z.get('enabled','true').lower()!='false' and ((z.text or '').strip() or z.get('text') or z.get('value')):
                    checked['issues'].append(v28.record_issue('UNVERIFIED','config-custom-modifier','Injected config modifier: preserve as explicit counterfactual, not a legal purchasable build'))
    checked['state']=v28.is_issue(checked['issues'])
    return checked

def main():
    v28.PATH_INSPECT={Path(x).name:Path(x) for x in sys.argv[1:] if x.lower().endswith('.xml') and Path(x).is_file()}
    v28.audit_build=audit_build;v28.audit_item=audit_item
    return v28.main()
if __name__=='__main__':raise SystemExit(main())
