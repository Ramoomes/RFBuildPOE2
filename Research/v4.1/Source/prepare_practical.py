"""Apply explicitly selected per-level group replacements to an exact archived baseline.
No candidate is automatically chosen. The JSON policy is the human-reviewed decision log.
Each change is constrained to listed Skills groups and (optional) exact verified tree Spec.
"""
import argparse,base64,csv,copy,hashlib,json,re,zlib
from pathlib import Path
import xml.etree.ElementTree as E

def sha(b):return hashlib.sha256(b).hexdigest()
def write(p,b):p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
def enc(b):return base64.urlsafe_b64encode(zlib.compress(b,9))+b'\n'
def read(p):return E.parse(p).getroot()
def gname(g):return g.find('Gem').get('nameSpec') if g.find('Gem') is not None else None
def main():
 a=argparse.ArgumentParser();a.add_argument('base',type=Path);a.add_argument('policy',type=Path);a.add_argument('out',type=Path);a=a.parse_args()
 index=list(csv.DictReader((a.base/'Human_Edition/INDEX.csv').open(encoding='utf-8-sig')));policy=json.loads(a.policy.read_text());audit=[]
 for level,decision in policy.items():
  rows=[r for r in index if r['level']==level and r['type']=='Основной'];assert len(rows)==1,(level,rows);r=rows[0];base=a.base/r['xml'];old=base.read_bytes();assert sha(old)==r['xml_sha256'];root=E.fromstring(old);ss=root.find('Skills/SkillSet');assert ss is not None
  rec=dict(level=level,base=base.name,changes=[])
  for patch in decision.get('groups',[]):
   donor=read(Path(patch['file']));ds=donor.find('Skills/SkillSet'); assert int(donor.find('Build').get('level'))==int(level);selected=[g for g in ds if g.tag=='Skill' and gname(g)==patch['name'] and g.get('enabled')!='false'];assert len(selected)==1,(patch,len(selected));matches=[g for g in ss if g.tag=='Skill' and gname(g)==patch.get('replace',patch['name'])];assert len(matches)<=1
   new=copy.deepcopy(selected[0]);
   if matches: pos=list(ss).index(matches[0]);ss.remove(matches[0]);ss.insert(pos,new)
   else:ss.append(new)
   rec['changes'].append(patch)
  for patch in decision.get('future',[]):
   donor=read(Path(patch['file']));src=next(g for g in donor.find('Skills/SkillSet') if gname(g)==patch['name']);g=copy.deepcopy(src);g.set('enabled','false');g.set('label',patch['label']);future_sets=root.findall('Skills/SkillSet');future=future_sets[-1] if len(future_sets)>1 else E.SubElement(root.find('Skills'),'SkillSet',{'id':'2','title':'Условные варианты, отключены'});future.append(g)
  for name in decision.get('disable',[]):
   for g in ss:
    if gname(g)==name:g.set('enabled','false')
  if decision.get('tree'):
   d=read(Path(decision['tree']));assert int(d.find('Build').get('level'))==int(level);spec=d.find('Tree/Spec');t=root.find('Tree');pos=list(t).index(t.find('Spec'));t.remove(t.find('Spec'));t.insert(pos,copy.deepcopy(spec));rec['tree']=decision['tree']
  note=decision['notes'];assert note and len(note.splitlines()[0])<160;root.find('Notes').text=note
  p=a.out/f'Kitava-v41-L{int(level):03}.xml';raw=E.tostring(root,encoding='utf-8',xml_declaration=True);write(p,raw);write(p.with_suffix('.pob.txt'),enc(raw));rec.update(new_sha=sha(raw),file=p.name);audit.append(rec)
 (a.out/'selected.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':main()
