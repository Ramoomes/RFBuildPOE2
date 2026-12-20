#!/usr/bin/env python3
"""Create two additive same-area affix templates. Never modify the public source."""
import sys, base64, hashlib, json, zlib
from pathlib import Path
from xml.etree import ElementTree as E
root=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
changes={'L016':{2:{'15% increased Movement Speed':'10% increased Movement Speed'},
                  3:{},6:{},7:{},8:{'+13 to Intelligence':'+12 to Intelligence'},
                  9:{'+13 to Intelligence':'+12 to Intelligence'}},
       'L065':{2:{},3:{},7:{},8:{'30% increased Fire Damage':'28% increased Fire Damage'},
               13:{'27% increased Block chance':'24% increased Block chance',
                   '+22% to Chaos Resistance':'+19% to Chaos Resistance'}}}
meta=[]
for stem,fix in changes.items():
    p=root/(stem+'.xml')
    q=E.parse(p);level=int(q.find('Build').get('level'));ilvl=15 if level==16 else 61
    for id,rs in fix.items():
        i=q.find(f'Items/Item[@id="{id}"]')
        assert i is not None and 'Rarity: RARE' in i.text
        lines=i.text.strip().splitlines()
        assert not any('Item Level:' in l for l in lines)
        lines.insert(3,f'Item Level: {ilvl}')
        for k,v in rs.items():
            assert lines.count(k)==1,(id,k,lines)
            lines[lines.index(k)]=v
        i.text='\n'+'\n'.join(lines)+'\n'
    fn=stem+'_AreaAffixes_v28'
    notes=q.find('Notes')
    if notes is None:notes=E.SubElement(q.getroot(),'Notes')
    notes.text=(notes.text or '')+f'\nv2.8 alternative: rare affix tiers capped at campaign zone ilvl {ilvl}. Retains unique targets as independent acquisition prerequisites; does not promise item drops, market availability or exact rolls.'
    xml=out/(fn+'.xml')
    q.write(xml,encoding='utf-8',xml_declaration=True)
    raw=xml.read_bytes();text=base64.urlsafe_b64encode(zlib.compress(raw,9)).rstrip(b'=')+b'\n';(out/(fn+'.pob.txt')).write_bytes(text)
    assert zlib.decompress(base64.urlsafe_b64decode(text.strip()+b'='*(-len(text.strip())%4)))==raw
    meta.append(dict(file=xml.name,sha256=hashlib.sha256(raw).hexdigest(),base=p.name,base_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),zone=ilvl,modified=fix))
(out/'Fallback_manifest.json').write_text(json.dumps(meta,indent=2)+'\n')
