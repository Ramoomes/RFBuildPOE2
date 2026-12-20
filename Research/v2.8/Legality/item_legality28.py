#!/usr/bin/env python3
"""Three-state, fail-closed Kitava RF item/build gate. Python 3.10+, stdlib only.

Native catalogue/receipts: export_legality.lua using pinned PoB2. This validates
supplied project data; it does not prove in-game availability, market price or
craft execution. See LEGALITY.md for known gaps and rules of evidence.
"""
import argparse,collections,functools,hashlib,itertools,json,math,re
from pathlib import Path
from xml.etree import ElementTree as ET
from dataclasses import dataclass

RANGE=re.compile(r'\((-?\d+(?:\.\d+)?)-(-?\d+(?:\.\d+)?)\)')
NUM=re.compile(r'-?\d+(?:\.\d+)?')
ATOM=re.compile(fr'{RANGE.pattern}|{NUM.pattern}')
SHAPE=re.compile(fr'{RANGE.pattern}|{NUM.pattern}')
META=re.compile(r'\{([^{}]+)\}')
COLORS=('Ruby','Emerald','Sapphire','Diamond')
SOURCES='pinned PoB2 Data: ModItem, ModJewel, ModVeiled, ModBloodmarked, ModCorrupted, Essence, LiquidEmotions'
SPECIAL_UNIQUE={'Against the Darkness','Heart of the Well','Megalomaniac','Voices','The Adorned','Heroic Tragedy','Undying Hate','From Nothing','Controlled Metamorphosis','Prism of Belief','Pale Sovereign\'s Demand'}
MODEL_BLOCKERS={'weapon-set-timing','unknown-item-level','ambiguous-affix-origin','roll-unverified','catalog-incomplete','unknown-implicit','unproved-craft-order','unknown-unique-variant','noncurrent-unique','unknown-tree-bonus','secondary-ascendant','anointment','special-unique','unknown-gear-requirement','unknown-augments','unknown-rune-effect','unbound-pob-gem','merged-stat'}

def norm(s):
    s=META.sub('',s).replace('–','-').replace('−','-').replace('’',"'")
    return ' '.join(s.casefold().split())
def shape(s):
    return SHAPE.sub('#',norm(s)).replace('+#','#')
def template(r):
    values=[]
    for m in ATOM.finditer(norm(r)):
        lo=float(m[1] if m[1] is not None else m[0]); hi=float(m[2]) if m[2] is not None else lo
        values.append((min(lo,hi),max(lo,hi)))
    return tuple(values)
def numeric(s):
    out=[]
    for m in ATOM.finditer(norm(s)):
        out.extend((float(m[1]),float(m[2])) if m[1] is not None else (float(m[0]),))
    return tuple(out)
def rolls_match(s,r,scalars=(1,)):
    if shape(s)!=shape(r): return False
    if RANGE.search(norm(s)):
        return template(s)==template(r) and not any(v<=0 for v in scalars)
    raw=numeric(s); expected=template(r)
    if len(raw)!=len(expected): return False
    for scalar in scalars:
        if all((v==lo if lo==hi and scalar==1 else
                 math.floor(min(lo*scalar,hi*scalar)+1e-8)-1e-8<=v<=math.ceil(max(lo*scalar,hi*scalar)-1e-8)+1e-8)
               for v,(lo,hi) in zip(raw,expected)): return True
    return False

def parse_log(*files):
    for p in files:
        with Path(p).open(encoding='utf-8') as f:
            for ln in f:
                h,sep,tail=ln.partition('\t')
                if sep and h in ('MOD','UNIQUE','ITEM','BUILD','BASE'):
                    try: yield h,json.loads(tail)
                    except json.JSONDecodeError as e: raise RuntimeError(f'{p}, row {h}: {e}') from e

def asdict(v): return v if isinstance(v,dict) else {}
def tag_from(raw): return set(META.findall(raw)) if raw else set()
def plain(raw):return META.sub('',raw).strip()

@dataclass(frozen=True)
class Mod:
    id:str
    pool:str
    group:str
    side:str
    level:int
    lines:tuple[str,...]
    keys:tuple[str,...]=()
    weights:tuple[int,...]=()
    traits:tuple[str,...]=()
    ess:tuple[tuple[str,str],...]=()
    emotions:tuple[tuple[str,bool,str],...]=()
    @classmethod
    def parse(cls, m):
        return cls(m['id'],m['pool'],m['group'],m['side'],m.get('level',0),tuple(m['lines']),tuple(m.get('weightKey') or ()),tuple(m.get('weightVal') or ()),tuple(m.get('tag') or ()),tuple(asdict(m.get('essence')).items()),tuple((v['color'],v.get('radius',False),v['name']) for v in (m.get('emotions') or [])))
    def weight(self,tags):
        return next((w for k,w in zip(self.keys,self.weights) if k in tags),0)

class Catalog:
    def __init__(self, rows):
        self.mods=[]; self.uniques=collections.defaultdict(list); self.shape=collections.defaultdict(list); self.bases={}
        for h,r in rows:
            if h=='MOD':
                m=Mod.parse(r);self.mods.append(m)
                for s in sorted(set(map(shape,m.lines))): self.shape[s].append(m)
            elif h=='UNIQUE': self.uniques[(r['title'],r['base'])].append(r)
            elif h=='BASE': self.bases[r['id']]=r
        for x in self.shape.values(): x.sort(key=lambda m:(m.pool,m.id))
    @functools.lru_cache(maxsize=10000)
    def candidates(self,line):return self.shape.get(shape(line),())

def provenance(m: Mod,d,lflags):
    tags=set(asdict(d.get('baseTags'))); it=d.get('type',''); subtype=d.get('subtype','')
    influence=set(asdict(d.get('influence'))) & {'decay'} # promote other verified influence tags explicitly
    if 'decay' in influence and not any(name=='Katla\'s Gloom' for name in d.get('runes',[])):
        influence.remove('decay') # a pasted line is not proof of the required named rune.
    base=str(d.get('base',''))
    color=next((col for col in COLORS if col in base),None)
    em=tuple(n for c,r,n in m.emotions if c==color and r==('time-lost' in base.casefold()))
    if em and (m.id.startswith('Crafted') or (m.id=='JewelRadiusLargeSize' and 'crafted' in lflags)):
        return 'emotion:'+';'.join(sorted(set(em))), True
    if m.pool==d.get('pool') and m.weight(tags)>0:
        return ('desecrated-normal' if 'desecrated' in lflags else 'normal'),True
    if m.pool==d.get('pool') and m.weight(tags|influence)>0 and ('decay' in m.keys):
        return 'Katla/Decay', True
    if (it in dict(m.ess) or subtype in dict(m.ess)):
        return 'essence:'+dict(m.ess).get(it,dict(m.ess).get(subtype)),True
    if m.pool=='Desecrated' and m.weight(tags)>0:
        return 'desecrated', True
    if m.pool=='Bloodmarked' and m.weight(tags)>0: return 'bloodmarked',True
    if em:
        return 'emotion:'+';'.join(sorted(set(em))), True
    return 'source/base unverified', False

def scalar_choices(ln,d,m):
    if d.get('craft') and ln.get('valueScalar') not in (None,0,1):
        return tuple({1,ln['valueScalar']})
    # Trade records can already include catalyst scaling. Presence of quantity and matching affinity
    # is not derivable for every legacy layout: keep unscaled first, caller flags unresolved source.
    c=d.get('catalystQuality',0) or 0
    catalyst=d.get('catalyst')
    permitted=(('life',),('mana',),('defences','armour','evasion','energy_shield'),('physical',),('fire',),
        ('cold',),('lightning',),('chaos',),('attack',),('caster',),('speed',),('attribute',),('minion',))
    scales={1.0}
    if c>0 and isinstance(catalyst,int) and 1<=catalyst<=len(permitted) and set(permitted[catalyst-1]).intersection(m.traits):
        scales.add(1+c/100)
    return tuple(sorted(scales))

def record_issue(severity,rule,detail,**extra):
    return dict(severity=severity,rule=rule,detail=detail,**extra)

def cap_for(d,proof_mods=()):
    if d.get('rarity')=='MAGIC': p=s=1
    elif d.get('rarity')!='RARE': p=s=0
    elif d.get('type')=='Jewel' and not(d.get('subtype')=='Abyss' and d.get('corrupted')): p=s=2
    else: p=s=3
    for l in d.get('_base_implicit_lines', ()):
        v=re.fullmatch(r'([+-]\d+) (prefix|suffix) modifiers? allowed',norm(l))
        if v and d.get('rarity') in ('RARE','MAGIC'):
            if v[2]=='prefix':p+=int(v[1])
            else:s+=int(v[1])
    if "Serle's Triumph" in d.get('runes',[]) and "Serle's Triumph" in asdict(d.get('maxRunes')) and d.get('rarity') in ('RARE','MAGIC'):
        s+=1
    for m in proof_mods:
        if m.id=='CraftedJewelAdditionalPrefixAllowed': p+=1
        if m.id=='CraftedJewelAdditionalSuffixAllowed': s+=1
    # Other line text is deliberately not allowed to raise a count by fiat.
    return max(0,p),max(0,s)

def is_issue(issues):return ('ILLEGAL' if any(x['severity']=='ILLEGAL' for x in issues) else
                              'UNVERIFIED' if issues else 'PASS')
def raw_check(text,d,issues):
    txt=[x.strip() for x in text.splitlines() if x.strip()]
    mode=tuple(plain(x) for x in txt)
    declared=next((x.split(':',1)[1].strip().split() for x in txt if x.startswith('Sockets:')),None)
    declared_runes=[x.split(':',1)[1].strip() for x in txt if x.startswith('Rune:')]
    if declared_runes and declared is not None and len(declared_runes)>len(declared):
        issues.append(record_issue('ILLEGAL','too-many-runes','More named augment fields than declared sockets',sockets=len(declared),runes=declared_runes))
    occupied=sum(1 for r in d.get('runes',[]) if r and r!='None')
    if occupied>d.get('sockets',0):
        issues.append(record_issue('ILLEGAL','too-many-runes','More active augments than native sockets',used=occupied,capacity=d.get('sockets')))
    bad=[r for r in declared_runes if r!='None' and r not in asdict(d.get('maxRunes'))]
    if bad:
        issues.append(record_issue('UNVERIFIED','augment-catalog-compatibility','Named augment missing from this base/rarity in pinned catalog',runes=bad))
    if declared is not None and d.get('socketLimit') is not None and len(declared)>d['socketLimit']:
        issues.append(record_issue('UNVERIFIED','socket-cap-exception-unproved','Exceeds base augment cap; exception not established',declared=len(declared),base_cap=d['socketLimit']))
    if declared_runes and occupied!=sum(r!='None' for r in declared_runes):
        issues.append(record_issue('UNVERIFIED','unknown-rune-effect','PoB imported a differing number of named augments',declared=declared_runes,poB=d.get('runes')))
    if any(x.startswith('Catalyst:') for x in txt) and d.get('type') not in ('Ring','Amulet','Belt'):
        issues.append(record_issue('UNVERIFIED','catalyst-on-unverified-base','No catalyst source verified for this item type'))
    if any(('fractured' in tag_from(x) and 'desecrated' in tag_from(x)) for x in txt):
        issues.append(record_issue('ILLEGAL','fractured-desecration','Explicitly both Fractured and Desecrated; GGG 1.0.0 prohibits this'))
    if any('custom' in tag_from(x) for x in txt):
        issues.append(record_issue('UNVERIFIED','custom-modifier','Raw XML includes a custom modifier; provenance must be established'))
    if any('corrupted' in tag_from(x) for x in txt) and not d.get('corrupted') and not any(x in ('Corrupted','Twice Corrupted') for x in mode):
        issues.append(record_issue('UNVERIFIED','implicit-without-corruption','A corruption implicit is shown without a corroborating corruption state'))
    if any('disabled' in tag_from(x) for x in txt):
        issues.append(record_issue('UNVERIFIED','disabled-item-stat','Disabled item stat changes mechanics; verify actual item/variant'))
    return txt

def filtered_lines(d):
    return [ln for ln in d.get('explicit',[]) if not any(ln.get(k) for k in ('enchant','rune','corrupted','bonded','disabled'))]
def line_flags(ln):
    return {f for f in ('fractured','desecrated','crafted','prefix','suffix') if ln.get(f)}
def get_masks(lines,m,first,strict=True,d=None):
    """An affix can contain multiple stat lines; every atom consumes one actual line."""
    per=[]
    for shapeLine in m.lines:
        opts=[]
        for j,ln in enumerate(lines):
            s=ln['line']
            if shape(s)==shape(shapeLine) and (not strict or rolls_match(s,shapeLine,scalar_choices(ln,d,m))):
                opts.append(j)
        if not opts:return
        per.append(opts)
    for selected in itertools.product(*per):
        if first in selected and len(set(selected))==len(selected):
            yield sum(1<<i for i in selected)

def solve_cover(options,n,cap=None,groups=True,limit=30000):
    """Exact cover over whole affix records; no duplicate IDs/groups. Deterministic bounded search."""
    seen=0; allmask=(1<<n)-1; exhausted=False
    cats=[sorted(x,key=lambda z:(-z[0].bit_count(),z[1].id,z[1].pool)) for x in options]
    memo=set()
    def rec(mask,chosen,g,p,s):
        nonlocal seen,exhausted
        seen+=1
        if seen>limit:
            exhausted=True
            return None
        if mask==allmask:
            if cap:
                actual=cap_for(cap,[m for _,m in chosen])
                if p>actual[0] or s>actual[1]:return None
            return chosen
        k=(mask,g,p,s)
        if k in memo:return None
        memo.add(k)
        indexes=[i for i in range(n) if not mask&(1<<i)]
        j=min(indexes,key=lambda i:sum(not mask&a and (not groups or m.group not in g) for a,m in cats[i]))
        for a,m in cats[j]:
            if mask&a or (groups and m.group in g):continue
            x=rec(mask|a,chosen+[(a,m)],g|{m.group},p+(m.side=='Prefix'),s+(m.side=='Suffix'))
            if x is not None:return x
        return None
    fit=rec(0,[],frozenset(),0,0)
    return fit,exhausted

def map_affixes(lines,d,cat,issues):
    n=len(lines)
    allsets=[set() for _ in lines]; strictsets=[set() for _ in lines]; loose_side=[set() for _ in lines]; reasons={}
    if n>25:
        issues.append(record_issue('UNVERIFIED','unexpected-affix-count','Oversized list needs manual reconciliation',count=n)); return []
    for i,ln in enumerate(lines):
        tags=line_flags(ln)
        for m in cat.candidates(ln['line']):
            if m.pool=='Corruption' or m.side not in ('Prefix','Suffix'):continue
            source,allowed=provenance(m,d,tags)
            if not allowed and m.pool not in (d.get('pool'),'Exclusive','Desecrated','Bloodmarked'):continue
            soft=list(get_masks(lines,m,i,False,d))
            if not soft:continue
            if allowed:
                loose_side[i].add((m.side,m.group))
            for mask in soft:allsets[i].add((mask,m))
            for mask in get_masks(lines,m,i,True,d):
                if allowed and (m.level<=(d.get('ilvl') or 999) or source.startswith('essence:')):
                    # Caller tags are hints, not authority; known Decay IDs are prefixes
                    strictsets[i].add((mask,m)); reasons[m.id]=source
    # Even one unknown line must not hide a proved >capacity lower bound. Only use
    # unique side/group assignments with no alternative source interpretation.
    # Hybrid IDs are whole-atom candidates, never count their multiple lines twice.
    known={'Prefix':{},'Suffix':{}}
    for i,x in enumerate(loose_side):
        exact_loose={(m.side,m.group) for mask,m in strictsets[i]}
        if exact_loose:
            # Prefer exact numerical match, but do not infer uniqueness from a bad tier alone.
            x=exact_loose
        if len(x)==1:
            side,grp=next(iter(x));known[side][grp]=lines[i]['line']
    extras=tuple(m for options in strictsets for _,m in options if m.id.startswith('CraftedJewelAdditional'))
    p,s=cap_for(d,{m.id:m for m in extras}.values())
    # Do not reject in presence of a currently unverified cap-changing enchant/explicit.
    floating_cap=any(re.search(r'[+-]\d+ (?:prefix|suffix) modifiers? allowed',ln['line'],re.I) for ln in lines) and not extras
    all_atoms_exact=all(strictsets) and bool(strictsets)
    if not floating_cap and all_atoms_exact:
        for side,c in [('Prefix',p),('Suffix',s)]:
            if len(known[side])>c:
                if d.get('type')=='Jewel' and d.get('corrupted') and len(known[side])==c+1:
                    issues.append(record_issue('UNVERIFIED','corrupted-extra-jewel-affix','One extra Jewel affix needs proof of specific corruption outcome',side=side,groups=known[side]))
                    continue
                issues.append(record_issue('ILLEGAL','affix-side-overflow',f'{len(known[side])} distinct {side} groups > {c}',
                    side=side,cap=c,groups=known[side]))
    fit,exhausted=solve_cover(strictsets,n,d)
    if fit is not None:
        out=[]
        for mask,m in fit:
            z=[ln for j,ln in enumerate(lines) if mask&(1<<j)]
            fs=set().union(*(line_flags(l) for l in z))
            rule_source=reasons.get(m.id,'')
            expected=m.side.casefold()
            if ({'prefix','suffix'}&fs)-{expected}:
                # Incorrect serialization is separately dangerous for magnitude effects.
                issues.append(record_issue('UNVERIFIED','affix-tag-disagrees',
                    f'{m.id} is {expected}, not the supplied PoB side',line=z[0]['line'],source=rule_source))
            if 'desecrated' in fs and rule_source=='Katla/Decay':
                issues.append(record_issue('UNVERIFIED','desecration-tag-disagrees',
                    f'{m.id} found in current Decay pool, not Desecrated pool',line=z[0]['line']))
            if 'crafted' in fs and not (rule_source.startswith('emotion:') or rule_source.startswith('essence:') or rule_source=='Katla/Decay'):
                issues.append(record_issue('UNVERIFIED','unproved-craft-order',f'{m.id} craft source/checkpoint is not established'))
            out.append(dict(id=m.id,group=m.group,side=m.side,level=m.level,lines=[l['line'] for l in z],origin=rule_source,flags=sorted(fs)))
        if n and d.get('type') not in ('Jewel',) and not d.get('ilvl') and any(z['level']>1 for z in out):
            issues.append(record_issue('UNVERIFIED','unknown-item-level','Tier level check deferred: original item lacks Item Level'))
        # Validate craft-tag distinct groups, not per-line counts.
        if sum('desecrated' in z['flags'] for z in out)>1 and d.get('type')!='Jewel':
            issues.append(record_issue('UNVERIFIED','multiple-desecrated-source','Multiple tagged groups require a documented exception'))
        if sum('fractured' in z['flags'] for z in out)>1:
            issues.append(record_issue('UNVERIFIED','multiple-fractures-source','Cannot infer simultaneous fracture origin or reforge path from final XML'))
        if len([z for z in out if z['origin'].startswith('emotion:') and 'crafted' in z['flags']])>1:
            issues.append(record_issue('UNVERIFIED','multiple-liquid-source','Rules of liquid replacement and fractured exceptions require source proof'))
        return out
    alt, exhausted0=solve_cover(strictsets,n,None,False)
    if alt and not floating_cap:
        nd={m.group for _,m in alt}
        valid_groups,exhausted1=solve_cover(strictsets,n,None)
        if not valid_groups and not exhausted1:
            # All raw atoms have matching rolls, but several special crafting/mod groups may
            # be omitted by PoB's catalogue. Confirm only ordinary-registry group collision.
            if all(m.pool==d.get('pool') and m.weight(set(asdict(d.get('baseTags'))))>0 for _,m in alt) and not any(not loose_side[j] for j in range(n)):
                issues.append(record_issue('ILLEGAL','duplicate-modifier-group','All plausible normal-range assignments reuse exclusive groups',
                    groups=sorted(nd),assignment=[m.id for _,m in alt]))
    for i,ln in enumerate(lines):
        if strictsets[i]:continue
        ss=allsets[i]
        if d.get('type')=='Ring' and 'increased light radius' in norm(ln['line']) and not d.get('catalystQuality'):
            possible=[m for _,m in ss if m.group=='LightRadiusAndManaRegeneration' and any(rolls_match(ln['line'],line,(1.2,)) for line in m.lines)]
            if possible and any('increased mana regeneration rate' in norm(x['line']) and any(rolls_match(x['line'],rr,(1.2,)) for m in possible for rr in m.lines) for x in lines):
                issues.append(record_issue('UNVERIFIED','unserialized-catalyst-hybrid','Compatible with one tier-3 mana regeneration/light-radius suffix after Neural quality, but catalyst metadata or true base roll is missing.',ids=sorted({m.id for m in possible})))
                continue
        if not ss:
            typ='catalog-incomplete'
        elif any(not provenance(m,d,line_flags(ln))[1] for _,m in ss):
            typ='ambiguous-affix-origin'
        elif d.get('type')=='Ring' and d.get('catalyst')!=12 and re.fullmatch(r'\+\d+ to intelligence',norm(ln['line'])) and numeric(ln['line'])[0]>=42:
            # The matching +(35-50) upgrade is an enchant and does not fit this explicit position.
            # Bound uses current ring normal tiers (33) even granting 1.22x magnitude (~40).
            issues.append(record_issue('UNVERIFIED','intelligence-explicit-source','Ring Intelligence explicit exceeds ordinary and 1.22x magnitude bounds. +35–50 upgraded Intelligence belongs in the corruption-enchant section.',line=ln['line']))
            continue
        elif d.get('ilvl') and all(m.level>d['ilvl'] for _,m in ss):
            typ='item-level-tier-unverified'
        else: typ='roll-unverified'
        issues.append(record_issue('UNVERIFIED',typ,f"No complete current atom for {ln['line']!r}",
                    candidates=sorted({m.id for _,m in ss})))
    if n and all(strictsets):
        issues.append(record_issue('UNVERIFIED','no-full-affix-cover','No compatible bounded assignment with source, groups, side caps and roll ranges',
                      exhausted=exhausted or exhausted0))
    return []

def check_unique(d,cat,issues):
    title=d.get('title')
    variants=cat.uniques.get((title,d.get('base')),())
    if not variants:
        issues.append(record_issue('UNVERIFIED','unknown-unique-variant','Title/base pair unverified in current source'))
        return
    if title in SPECIAL_UNIQUE:
        issues.append(record_issue('UNVERIFIED','special-unique','Variable unique needs its mechanic-specific mod pool, caps and provenance'))
        return
    def exact_fields(v):
        need=v.get('explicit',())
        live=filtered_lines(d)
        unmatched=[]
        for x in live:
            if not any(rolls_match(x['line'],z['line'],(1,x.get('valueScalar',1) or 1)) for z in need):
                unmatched.append(x['line'])
        missing=[z['line'] for z in need if not any(shape(x['line'])==shape(z['line']) for x in live)]
        return unmatched,missing
    best=min((exact_fields(v) for v in variants),key=lambda b:len(b[0])+len(b[1]))
    if any(best):
        issues.append(record_issue('UNVERIFIED','noncurrent-unique','Explicit set is not the pinned current-roll template',
          unmatched_current=best[0],missing_current=best[1]))
    limit={v.get('limit') for v in variants if v.get('limit')}
    if limit and d.get('limit') is not None and d['limit'] not in limit:
        issues.append(record_issue('UNVERIFIED','unique-limit','Serialized limit differs from current template',template=sorted(limit),actual=d['limit']))

def audit_item(text,d,cat):
    issues=[]
    if not d or d.get('error') or not d.get('base'):
        return dict(state='UNVERIFIED',issues=[record_issue('UNVERIFIED','native-base-missing',(d or {}).get('error','No parsed PoB item or base'))],affixes=[])
    d={**d,'_base_implicit_lines':cat.bases.get(d['baseId'],{}).get('implicits',())}
    txt=raw_check(text,d,issues)
    upgrades=[]
    for l in d.get('implicit',[]):
        val=l['line']
        if 'allocates ' in val.casefold():
            issues.append(record_issue('UNVERIFIED','anointment','Confirm specific instillation recipe and restrictions',line=val))
        if (l.get('corrupted') or any('corrupted' in tag_from(x) and plain(x)==val for x in txt)):
            cand=[m for m in cat.candidates(val) if (m.pool=='Corruption' or m.id.startswith('CorruptionUpgrade')) and m.weight(set(asdict(d.get('baseTags'))))>0 and any(rolls_match(val,a) for a in m.lines)]
            upgrades.extend(set(m.group for m in cand if m.id.startswith('CorruptionUpgrade')) if all(m.id.startswith('CorruptionUpgrade') for m in cand) else [])
            if not cand:
                issues.append(record_issue('UNVERIFIED','unknown-implicit','Corruption atom or exact roll absent for current base',line=val))
        elif d.get('rarity') in ('MAGIC','RARE','NORMAL') and (d['baseId'] in cat.bases):
            expected=cat.bases[d['baseId']].get('implicits',[])
            if not any(rolls_match(val,x) for x in expected):
                issues.append(record_issue('UNVERIFIED','unknown-implicit','Implicit does not match exported base',line=val))
    for l in d.get('enchant',[]):
        if 'allocates ' in l.get('line','').casefold():
            issues.append(record_issue('UNVERIFIED','anointment','Confirm specific instillation recipe and restrictions',line=l['line']))
    if d['rarity'] in ('UNIQUE','RELIC'):
        check_unique(d,cat,issues); a=[]
    else:
        a=map_affixes(filtered_lines(d),d,cat,issues)
        if upgrades and a and d.get('type') in ('Ring','Belt','Amulet'):
            maxAffixes=sum(cap_for(d))
            if len(a)>maxAffixes-len(set(upgrades)):
                issues.append(record_issue('UNVERIFIED','upgraded-enchant-affix-sacrifice','Kamasa upgrade sacrifices one explicit per upgraded enchant; additional affix source/order unproved',upgraded=sorted(set(upgrades)),explicit_atoms=len(a),unmodified_capacity=maxAffixes))
    # Complete raw modifier coverage is not assumed from the importer. Especially crafted
    # items can be silently recanonicalized; active variants may intentionally discard lines.
    if d.get('craft') and any('custom' in tag_from(x) for x in txt):
        issues.append(record_issue('UNVERIFIED','unproved-craft-order','Imported sculpted craft requires a legal generation recipe'))
    return dict(state=is_issue(issues),issues=issues,affixes=a,title=d['title'],base=d['base'],ilvl=d.get('ilvl'),rarity=d['rarity'])

def load_xml(path):
    root=ET.parse(path).getroot()
    items={int(x.get('id')):x.text or '' for x in root.findall('./Items/Item')}
    tree=root.findall('./Tree/Spec');sets=root.findall('./Items/ItemSet')
    sk={z.get('title'):z for z in root.findall('./Skills/SkillSet')}
    specs={x.get('title'):x for x in tree}
    itemsets={x.get('title'):x for x in sets}
    return root,items,specs,itemsets,sk

def audit_build(row,spec,itset,skillset,results,dnative,stages=None):
    issues=[]
    if row.get('error'):return dict(state='UNVERIFIED',issues=[record_issue('UNVERIFIED','native-build-error',row['error'])])
    acts=row.get('inputsL',[])
    lv=row['level']; st=stages
    known=q=(max((x.get('questPoints',0) for x in acts),default=24) if not st else st['book_points'])
    pts_allow=max(0,lv-1)+q+(row.get('extra') or 0)
    pts=row.get('points',0)
    if pts>pts_allow:
        issues.append(record_issue('ILLEGAL','passive-point-budget','Paid passive allocations exceed supplied level and upper quest allowance',used=pts,capacity=pts_allow))
    elif not st and lv<65 and pts>lv-1:
        issues.append(record_issue('UNVERIFIED','unknown-tree-bonus','Quest grant timing not proven for this private stage',used=pts,unconditional=lv-1,max=pts_allow))
    if row.get('asc',0)>8:issues.append(record_issue('ILLEGAL','ascendancy-cap','More than eight first-ascendancy points',used=row['asc']))
    if row.get('secondaryAsc',0)>0:
        if row['secondaryAsc']>8:
            issues.append(record_issue('ILLEGAL','secondary-ascendancy-cap','More than eight secondary-ascendancy points',used=row['secondaryAsc']))
        else:issues.append(record_issue('UNVERIFIED','secondary-ascendant','Check level and legal source of secondary ascendancy'))
    if any(x>row.get('weaponAllowed',24) for x in row.get('weapon',[])):
        issues.append(record_issue('ILLEGAL','weapon-passive-budget','Excess weapon-set passive points'))
    if spec is not None and not spec.get('treeVersion','').startswith('1_0'):
        issues.append(record_issue('UNVERIFIED','legacy-tree','Current 1.0 path legality not established for tree version',version=spec.get('treeVersion')))
    if spec is not None and row.get('allocated'):
        wanted={int(x) for x in re.findall(r'\d+',spec.get('nodes',''))}
        lost=wanted-set(row['allocated'])
        if lost:
            issues.append(record_issue('UNVERIFIED','native-allocation-diff','Raw allocated nodes not retained by native engine',nodes=sorted(lost)))
    for name,got,req in zip(('Strength','Dexterity','Intelligence'),row.get('attributes',()),row.get('required',())):
        if got<req:
            issues.append(record_issue('ILLEGAL','attribute-budget','Active skill/item requirements exceed available attributes',attribute=name,actual=got,required=req))
    if row.get('spirit') is None:
        issues.append(record_issue('UNVERIFIED','native-spirit-unavailable','No native Spirit output'))
    elif row['spirit']<0:
        issues.append(record_issue('ILLEGAL','spirit-budget','Active simultaneous configuration exceeds Spirit',free=row['spirit']))
    for name,actual in asdict(row.get('uniqJewels')).items():
        if actual['n']>actual['limit']:
            issues.append(record_issue('ILLEGAL','unique-jewel-cap','Native jewel limit exceeded',title=name,**actual))
    active=row.get('itemSlots',[]);runeg=collections.defaultdict(list); by_slot={}
    for it in active:
        id=it['id']; slot=it['slot'];by_slot[slot]=id
        d=dnative.get(id,{})
        x=results.get(id)
        if x is None:
            issues.append(record_issue('UNVERIFIED','missing-native-item','No raw/audit record for active item',slot=slot,id=id)); continue
        if it.get('level') and lv<it['level']:
            issues.append(record_issue('ILLEGAL','item-level-requirement','Character level below native equip requirement',slot=slot,id=id,needed=it['level'],actual=lv))
        if x['state']!='PASS':
            issues.append(record_issue(x['state'],'item-gate',slot,id=id,name=x.get('title'),rules=sorted(set(z['rule'] for z in x['issues']))))
        if 'Sinister' in slot and d.get('rarity') in ('UNIQUE','RELIC'):
            issues.append(record_issue('ILLEGAL','sinister-jewel-type','Sinister socket cannot use a Unique',id=id,slot=slot))
        if 'Body Armour Jewel Socket' in slot and d.get('type')!='Jewel':
            issues.append(record_issue('ILLEGAL','body-jewel-type','Body socket requires a jewel',id=id,slot=slot))
        if 'Body Armour Jewel Socket' in slot and d.get('rarity') in ('UNIQUE','RELIC'):
            issues.append(record_issue('ILLEGAL','tabula-jewel-type','Tabula body socket cannot use a Unique',id=id,slot=slot))
        for r in d.get('runes',[]):
            kv=asdict(asdict(d.get('maxRunes')).get(r))
            if kv.get('limit'):
                runeg[kv.get('group',r)].append((kv['limit'],slot,r))
    for g,t in runeg.items():
        lim=min(x[0] for x in t)
        if len(t)>lim:
            issues.append(record_issue('ILLEGAL','augment-global-limit','Active simultaneous build exceeds a shared rune cap',group=g,entries=t,limit=lim))
    if spec is not None and row.get('allocated') is not None:
        alloc=set(row.get('allocated',[]))
        for so in spec.findall('./Sockets/Socket'):
            n=int(so.get('nodeId',0)); j=int(so.get('itemId',0))
            if j>0 and n in alloc and not asdict(row.get('jewelSockets')).get(str(n),{}).get('id'):
                issues.append(record_issue('UNVERIFIED','socket-native-coverage','Allocated socket absent from native active set',socket=n,item_id=j))
    for grp in row.get('skills',[]):
        if any(g.get('err') and g.get('name') for g in grp['skills']):
            issues.append(record_issue('UNVERIFIED','unbound-pob-gem','Enabled named skill has no resolved granted effect',group=grp['i']))
        names=collections.Counter(s['id'] for s in grp['support'])
        if any(v>1 for v in names.values()):
            issues.append(record_issue('ILLEGAL','duplicate-support-in-group','The same enabled support appears twice in one group',group=grp['i'],supports=dict(names)))
        for s in grp['support']:
            if not s.get('applied'):
                issues.append(record_issue('UNVERIFIED','enabled-support-not-applied','PoB did not apply support in group; check compatibility/game source',group=grp['i'],skill=s['name']))
        fam=collections.Counter(z for s in grp['support'] for z in (s.get('family') or []))
        if any(v>1 for v in fam.values()):
            issues.append(record_issue('ILLEGAL','support-family-conflict','Only one enabled support of same family per socket group',group=grp['i'],family=dict(fam)))
        if len(grp['support'])>5:
            issues.append(record_issue('ILLEGAL','support-slot-cap','More than five enabled support gems',group=grp['i'],n=len(grp['support'])))
    if itset is not None and itset.get('useSecondWeaponSet')=='true':
        issues.append(record_issue('UNVERIFIED','weapon-set-timing','Active output does not certify independent per-weapon-set interactions'))
    if skillset is None: issues.append(record_issue('UNVERIFIED','skillset-linkage','Raw SkillSet not found by native Loadout title'))
    return {**{k:row.get(k) for k in ('path','title','n','level','nativeActive','points','asc','attributes','required','spirit','main')},
            'state':is_issue(issues),'issues':issues,'active_slots':len(active)}

def batched(file,nfile,cat,stages):
    root,items,specs,itemsets,sk=load_xml(file)
    identity={}
    if nfile.parent.joinpath('subset/identity.json').is_file():
        identity=json.loads(nfile.parent.joinpath('subset/identity.json').read_text())
    native=[(h,{**r,**identity.get(r.get('path'),{})}) for h,r in parse_log(nfile) if r.get('file') in (None,file.name) and
                       (h!='BUILD' or r.get('path')==file.name or identity.get(r.get('path'),{}).get('path')==file.name)]
    natItems={r['id']:r for h,r in native if h=='ITEM'}
    natBuilds={r['n']:r for h,r in native if h=='BUILD'}
    cache={};res={}
    for i,t in items.items():
        d=natItems.get(i,{})
        cachekey=hashlib.sha256(t.strip().encode()).hexdigest()
        if cachekey not in cache:
            cache[cachekey]=audit_item(t,d,cat)
        res[i]=cache[cachekey]
    builds=[]
    for n,(name,x) in enumerate(specs.items(),1):
        r=natBuilds.get(n,{'error':'Missing native Build receipt','title':name,'n':n,'path':file.name})
        b=audit_build(r,x,itemsets.get(name),sk.get(name),res,natItems,stages.get(file.stem.split('_AreaAffixes_v28')[0]))
        b.setdefault('title',name);b.setdefault('n',n);b.setdefault('path',file.name)
        builds.append(b)
    return res,builds,len(cache),len(natBuilds),len(natItems)

def main():
    ap=argparse.ArgumentParser(__doc__)
    ap.add_argument('--catalog',type=Path,required=True)
    ap.add_argument('--log',type=Path,required=True,help='Tagged PoB export JSONL')
    ap.add_argument('--manifest',type=Path)
    ap.add_argument('--output',type=Path,required=True)
    ap.add_argument('--require-pass',action='store_true')
    ap.add_argument('xml',type=Path,nargs='+')
    a=ap.parse_args()
    a.output.mkdir(parents=True,exist_ok=True)
    c=Catalog(parse_log(a.catalog))
    assert c.mods, 'Empty affix catalog'
    stages={}
    if a.manifest:
        stages={p['id']:p for p in json.loads(a.manifest.read_text())['stages'] if 'book_points' in p}
    combined=[];items_all=[];audit=[]
    for f in a.xml:
        items,builds,unique,native_n,native_i=batched(f,a.log,c,stages)
        ic=collections.Counter(x['state'] for x in items.values()); bc=collections.Counter(x['state'] for x in builds)
        audit.append(dict(file=f.name,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),items=dict(ic),
                          unique_raws=unique,native_items=native_i,native_builds=native_n,loadouts=dict(bc)))
        combined.extend(builds)
        items_all.extend(dict(id=i,path=f.name,**x) for i,x in items.items())
    def wr(f,rs):
        (a.output/f).write_text(''.join(json.dumps(x,sort_keys=True,ensure_ascii=False)+'\n' for x in rs),encoding='utf-8')
    wr('Build_Legality.jsonl',combined); wr('Item_Legality.jsonl',items_all)
    wr('Confirmed_Violations.jsonl',(x for x in items_all+combined if x['state']=='ILLEGAL'))
    (a.output/'Coverage.json').write_text(json.dumps(dict(catalogued_affix_records=len(c.mods),catalogued_unique_pairs=len(c.uniques),
        summaries=audit,item_totals=dict(collections.Counter(x['state'] for x in items_all)),
        build_totals=dict(collections.Counter(x['state'] for x in combined))),ensure_ascii=False,indent=2),encoding='utf-8')
    print((a.output/'Coverage.json').read_text())
    if a.require_pass and any(x['state']!='PASS' for x in combined):return 2
    return 0

if __name__=='__main__':raise SystemExit(main())
