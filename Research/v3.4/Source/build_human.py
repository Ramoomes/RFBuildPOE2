"""Render v3.4 overlays from exact v3.3. Trees, equipment and skills are immutable."""
import argparse, base64, csv, hashlib, html, io, json, re, zipfile, zlib
from collections import Counter
from pathlib import Path, PurePosixPath
import xml.etree.ElementTree as ET

PIN='645cfc70ee8de420f39b5ef45d61d48c5007dfc403b94d0e73bd6b488ecd7261'
PALETTE={'main':'184, 218, 241','alt':'175, 96, 37','gear':'175, 96, 37','skill':'136, 136, 255','quest':'184, 218, 241','body':'200, 200, 200'}
def sha(b): return hashlib.sha256(b).hexdigest()
def dump(o): return (json.dumps(o,ensure_ascii=False,indent=2)+'\n').encode()
def exact_code(b): return base64.urlsafe_b64encode(zlib.compress(b,9))+b'\n'
def decode(b):
 b=b.strip(); return zlib.decompress(base64.urlsafe_b64decode(b+b'='*((-len(b))%4)))
def row_bytes(rows):
 s=io.StringIO(newline=''); w=csv.DictWriter(s,fieldnames=list(rows[0]),lineterminator='\n')
 w.writeheader();w.writerows(rows);return s.getvalue().encode()
def write(p,b): p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
def render(card):
 title=card['title'].strip();lines=[s.strip() for s in card['lines']]
 role=re.match(r'^(Основной|Альтернатива)\s*[—:–]\s*(.+)$',lines[0],re.I)
 if not re.search(r'\b(?:Основной|Альтернатива)\b',title,re.I) and role:
  title=title.replace(' · ',' · '+role[1]+' · ',1)
  lines[0]=role[2]
 a=[title]+lines
 assert title and 1<=len(lines)<=7 and all(a) and all(not re.search(r'[<>\x00-\x1f{}]',s) for s in a), title
 plain='\n'.join(a); assert len(plain)<=450,(title,len(plain))
 def dye(s,k): return '<rgb('+PALETTE[k]+')>{'+s+'}'
 def kind(s):
  if re.search(r'обязательно|не пропусти|необязательно|награда',s,re.I): return 'quest'
  if re.search(r'^(Оружие|Нужно|Экипировка|Предметы):',s,re.I): return 'gear'
  if re.search(r'Uncut|Radiance|Ember Fusillade|Time of Need|Withering Presence',s,re.I): return 'skill'
  return 'body'
 color='\n'.join([dye(title,'main' if re.search(r'основной',' '.join(a[:2]),re.I) else 'alt')]+[dye(s,kind(s)) for s in lines])
 assert re.sub(r'<rgb\([0-9, ]+\)>\{([^{}]+)\}',r'\1',color)==plain
 return title,plain,color
def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('prior',type=Path);p.add_argument('output',type=Path)
 p.add_argument('cards',nargs='+',type=Path);a=p.parse_args()
 orig=a.prior.read_bytes();assert sha(orig)==PIN
 cards={}
 for f in a.cards:
  v=json.loads(f.read_text());assert isinstance(v,dict) and not (cards.keys()&v.keys());cards.update(v)
 with zipfile.ZipFile(io.BytesIO(orig)) as z:
  xmls=sorted(n for n in z.namelist() if n.startswith('Adaptive_Progression/') and n.endswith('.xml'))
  assert len(xmls)==45 and {PurePosixPath(n).stem for n in xmls}==set(cards)
  old_rows={r['filename']:r for r in csv.DictReader(io.StringIO(z.read('Planner_Install/MANIFEST.csv').decode('utf-8-sig')))}
  files={};checks=[];rows=[];mainlevels=Counter();levels=set()
  for n in xmls:
   x=z.read(n);node=ET.fromstring(x);l=int(node.find('Build').get('level'));levels.add(l)
   stem=PurePosixPath(n).stem; base=n[:-4]; cn=base+'.pob.txt';pn=base+'.build'
   assert decode(z.read(cn))==x
   ip='Planner_Install/'+stem.replace('Kitava-Adaptive','Kitava-MP1',1)+'.build'
   title,plain,color=render(cards[stem]);scope=' '.join(plain.splitlines()[:2]); assert (bool(re.search(r'\bосновной\b',scope,re.I))^bool(re.search(r'\bальтернатива\b',scope,re.I))),title
   ismain=bool(re.search(r'\bосновной\b',scope,re.I))
   if ismain:mainlevels[l]+=1
   notes=re.compile(rb'<Notes>.*?</Notes>',re.S);assert len(notes.findall(x))==1
   y=notes.sub(lambda _:b'<Notes>'+html.escape(plain,quote=False).encode()+b'</Notes>',x,count=1)
   assert ET.fromstring(y).findtext('Notes')==plain and notes.sub(b'',x)==notes.sub(b'',y)
   names=ip.replace('Kitava-MP1','Kitava-HE2'); shown='Kitava RF | '+title
   for source,new in [(pn,pn),(ip,names)]:
    v=json.loads(z.read(source)); v['name']=shown;v['description']=color;files[new]=dump(v)
   files[n]=y;files[cn]=exact_code(y)
   r=dict(old_rows[PurePosixPath(ip).name]);r.update(filename=PurePosixPath(names).name,sha256=sha(files[names]),name=shown);rows.append(r)
   checks.append(dict(profile=stem,level=l,default=ismain,name=shown,visible=len(plain),xml=sha(y),planner=r['sha256']))
  assert set(mainlevels)==levels and set(mainlevels.values())=={1},mainlevels
  files['Planner_Install/MANIFEST.csv']=row_bytes(rows)
  for n in ('Install-Planner.ps1','install_planner.py'): files[n]=z.read(n)
  files['Human_Edition/INDEX.csv']=row_bytes(checks)
  files['Human_Edition/cards.json']=dump(cards)
  files['Human_Edition/BUILD_PROOF.json']=dump(dict(profiles=45,source_zip=PIN,levels=len(levels),max_visible=max(q['visible'] for q in checks),xml_only_notes=True,planner_only_name_description=True,client=False))
 for n in files: assert not (a.output/n).exists(),n
 for n,b in files.items(): write(a.output/n,b)
 print('Generated 45; longest visible:',max(q['visible'] for q in checks))
if __name__=='__main__':main()
