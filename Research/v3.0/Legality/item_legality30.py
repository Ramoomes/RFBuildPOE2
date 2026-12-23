#!/usr/bin/env python3
"""Additive 1.0 slot and augmentation evidence gates for project v3.0.

Run with the v2.8/v2.9 validators on PYTHONPATH; retained historical results
are not rewritten. PASS validates the covered evidence, not sale or live use.
"""
import re
import sys
from pathlib import Path
import item_legality29 as v29
import item_legality28 as v28

BELT_NOTE="https://pathofexile2.com/community/post/683/comment/1831"
SOURCE_UNIQUE={"legacy of runeseeker's call": "runeseeker's call",
               "legacy of candlemaker": "candlemaker",
               "legacy of greymake": "greymake",
               "legacy of hrimnor's hymn": "hrimnor's hymn",
               "legacy of elevore": "elevore"}
SLOT=re.compile(r"charm\s+(\d+)",re.I)
BELT=re.compile(r"^has (\d+) charm slots?$")
rec=v28.record_issue

def declared_augments(text):
    return [line.strip().partition(':')[2].strip() for line in text.splitlines()
            if line.strip().startswith("Rune:") and line.strip()!="Rune: None"]

def belt_implicit(d, issues):
    if d.get('type') != 'Belt' or d.get('rarity') not in ('NORMAL','MAGIC','RARE'):return
    imps=[v28.norm(x['line']) for x in d.get('implicit',[]) if not (x.get('corrupted') or x.get('enchant') or x.get('rune'))]
    vals=[int(m[1]) for t in imps if (m:=BELT.fullmatch(t))]
    if len(vals)!=1:
        issues.append(rec('UNVERIFIED','belt-slot-implicit-provenance','Expected an explicit ordinary base Charm Slot implicit; silent template fallback is not proof',candidates=imps))
    elif vals[0] not in (1,2):
        # Exact legacy/observed older instance is an independent provenance track.
        issues.append(rec('UNVERIFIED','belt-current-implicit-slot-cap','GGG 1.0 changed ordinary implicit to 1–2; old PoB generic base still permits 3',declared=vals[0],source=BELT_NOTE))
    # Pinned PoB's generic wording is singular even when a user wrote the normal plural.
    # The v28 matcher rejects this grammatical difference; only this cap-checked line is identical.
    if vals and vals[0] in (1,2):
        issues[:]=[i for i in issues if not (i['rule']=='unknown-implicit' and isinstance(i.get('line'),str)
                    and BELT.fullmatch(v28.norm(i['line'])))]

def source_rune_rules(title, names, catalog, issues):
    title=v28.norm(title)
    same=[n for n in names if SOURCE_UNIQUE.get(v28.norm(n))==title]
    if same:
        # v28 audit_item already had a form of same-source check; avoid a duplicate rule id.
        if not any(z['rule']=='aldur-own-source' for z in issues):
            issues.append(rec('ILLEGAL','aldur-own-source','GGG 1.0: an Aldur Legacy cannot be socketed into its source unique',runes=same,item=title,source=BELT_NOTE))
    if title=="runeseeker's call":
        bad=[n for n in names if catalog.get(n,{}).get('kind') and v28.norm(catalog[n]['kind'])!='rune']
        if bad and not any(z['rule']=='runeseeker-rune-only' for z in issues):
            issues.append(rec('ILLEGAL','runeseeker-rune-only','Catalog identifies a non-Rune augment in a Rune-only item',augments=bad))

def audit_item(text,d,cat):
    out=v29.audit_item(text,d,cat)
    if d and d.get('base'):
        belt_implicit(d,out['issues'])
        source_rune_rules(d.get('title') or '',declared_augments(text),v28.asdict(d.get('maxRunes')),out['issues'])
        # Unlike the underlying ordinary wand base, current *unique* Runeseeker
        # has five fixed sockets in the canonical unique template. Never waive
        # the sixth-socket receipt requirement on legal-cap inference alone.
        if v28.norm(d.get('title') or '')=="runeseeker's call" and d.get('rarity')=='UNIQUE' \
            and any(v28.norm(z['line'])=='100% increased effect of socketed runes' for z in d.get('explicit',[])) \
            and any(v28.norm(z['line'])=='only runes can be socketed in this item' for z in d.get('explicit',[])) \
            and type(d.get('sockets')) is int and d['sockets']<=5:
            out['issues'][:]=[i for i in out['issues'] if not (i['rule']=='socket-cap-exception-unproved' and i.get('declared',6)<=5)]
    out['state']=v28.is_issue(out['issues'])
    return out

def charm_capacity(native,itset,issues):
    if itset is None: return None,[]
    raw=[(int(m[1]),s.get('active')=='true') for s in itset.findall('Slot')
         if (m:=SLOT.fullmatch(s.get('name',''))) and s.get('itemId','0').isdigit() and int(s.get('itemId','0'))>0]
    # Read the raw authored file, because native loading can remove excess slots.
    cap=native.get('charmLimit')
    if raw and (type(cap) is not int or not 0<=cap<=6):
        issues.append(rec('UNVERIFIED','charm-capacity-native-missing','No verified total native CharmLimit for authored charm equipment',equipped=[i for i,_ in raw]))
    elif raw and (max(i for i,_ in raw)>cap or len(raw)>cap):
        issues.append(rec('ILLEGAL','charm-slot-capacity','Authored occupied slots exceed total current belt/passive capacity',equipped=[i for i,_ in raw],capacity=cap))
    if any(on for _,on in raw):
        issues.append(rec('UNVERIFIED','charm-active-conditional','Manual planner charm activation is temporary; cannot assume persistent damage or mitigation',equipped=[i for i,on in raw if on]))
    return cap,[i for i,_ in raw]

def audit_build(row,spec,itset,skillset,results,dnative,stages=None):
    b=v29.audit_build(row,spec,itset,skillset,results,dnative,stages)
    if row.get('error'):return b
    # Some of the prior audit paths lacked raw matching; never infer an absent item set.
    if itset is None:
        b['issues'].append(rec('UNVERIFIED','itemset-linkage','Raw item set was not matched to the native profile'))
    cap, used=charm_capacity(row,itset,b['issues'])
    b['charm_limit_native']=cap;b['charm_slots_in_xml']=used
    b['state']=v28.is_issue(b['issues'])
    return b

def main():
    v28.PATH_INSPECT={Path(x).name:Path(x) for x in sys.argv[1:] if x.lower().endswith('.xml') and Path(x).is_file()}
    v28.audit_build=audit_build;v28.audit_item=audit_item
    return v28.main()
if __name__=='__main__':raise SystemExit(main())
