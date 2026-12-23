#!/usr/bin/env python3
"""Read-only v3.4 structural verification against earlier installed Build Planner cards."""
import argparse, collections, csv, json, re, sys, unicodedata, zipfile
from pathlib import Path
OPEN = re.compile(r'<([A-Za-z][A-Za-z0-9_]*(?:\([^<>]*\))?)>\{')
RGB = re.compile(r'^rgb\(\s*(\d{1,3}),\s*(\d{1,3}),\s*(\d{1,3})\s*\)$')
ATTR = re.compile(r'\b(?:STR|DEX|INT)\b|требовани\w* атрибут', re.I)
TOKEN_JUNK = re.compile(r'<[^\n>]+>')
def visible(raw):
    t, stack, colors = [], [], []
    i = 0
    while i < len(raw):
        m = OPEN.match(raw, i)
        if m:
            name = m[1]
            stack.append(name)
            if name.startswith('rgb'):
                g = RGB.fullmatch(name)
                if not g or any(int(x)>255 for x in g.groups()): raise ValueError(name)
                colors.append(g.groups())
            i = m.end()
        elif raw[i] == '}':
            if not stack: raise ValueError('unexpected }')
            stack.pop(); i += 1
        else:
            t.append(raw[i]); i += 1
    if stack: raise ValueError(f'open spans: {stack}')
    v = unicodedata.normalize('NFC',''.join(t))
    if TOKEN_JUNK.search(v): raise ValueError('unrendered tag')
    return v, colors
def load(loc):
    if loc.is_file() and zipfile.is_zipfile(loc):
        with zipfile.ZipFile(loc) as z:
            assert not z.testzip(),'archive CRC failure'
            names=[n for n in z.namelist() if n.startswith('Planner_Install/') and n.endswith('.build')]
            assert all(len(Path(n).parts)==2 for n in names), 'nested install paths'
            return {keyname(Path(n).name): json.loads(z.read(n)) for n in names}
    d=loc/'Planner_Install' if (loc/'Planner_Install').exists() else loc
    names=list(d.rglob('*.build'))
    assert all(n.parent==d for n in names),'nested install paths'
    return {keyname(n.name):json.loads(n.read_bytes()) for n in names}
def keyname(name):return re.sub(r'^Kitava-(?:MP1|HE2)-','Kitava-',name)
def main():
    p=argparse.ArgumentParser()
    p.add_argument('old',type=Path);p.add_argument('new',type=Path);a=p.parse_args()
    prev,now=load(a.old),load(a.new)
    flags=[]
    if len(prev)!=45 or len(now)!=45:flags.append(('COUNT',len(prev),len(now)))
    if set(prev)!=set(now):flags.append(('KEYS',sorted(set(prev)-set(now)),sorted(set(now)-set(prev))))
    w=csv.writer(sys.stdout);w.writerow(('filename','level','title','chars_visible','chars_raw','palette','factual_scope','first_line','technical_flags'))
    counts=collections.Counter()
    for n,b in sorted(now.items()):
        errors=[]
        try:v,colors=visible(b['description'])
        except (KeyError,ValueError) as e:v,colors='',[];errors.append('markup:'+str(e))
        if not v.strip() or len(v)>450:errors.append('visible_size')
        if ATTR.search(v):errors.append('attrs_in_visible')
        if not colors:errors.append('no_desc_colors')
        title=b.get('name','')
        first=v.strip().splitlines()[0] if v.strip() else ''
        key=re.search(r'L(\d{3})',n); l=int(key[1]) if key else '' 
        if not title or not l:errors.append('label_format')
        if n in prev:
            mods=[k for k in (set(prev[n])|set(b))-{'name','description'} if prev[n].get(k)!=b.get(k)]
            if mods:errors.append('payload_diff:'+','.join(sorted(mods)))
        if re.search(r'\b(?:Основн(?:ой|ая)|Рекомендуемая)\b',first,re.I):counts[l]+=1
        if errors:flags.append((n,errors))
        w.writerow((n,l,title,len(v),len(b.get('description','')),sorted(set(colors)),len(v.splitlines()),first,'; '.join(errors)))
    levels={int(r[1]) for n in now if (r:=re.search(r'L(\d{3})',n))}
    bad={i:counts[i] for i in sorted(levels) if counts[i]!=1}
    print(json.dumps(dict(files=len(now),levels=len(levels),firstline_defaults=dict(counts),review_defaults=bad,flags=flags),ensure_ascii=False),file=sys.stderr)
    return bool(flags)
if __name__=='__main__':raise SystemExit(main())
