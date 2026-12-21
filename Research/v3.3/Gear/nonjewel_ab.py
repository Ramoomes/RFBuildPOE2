"""Matched one-slot historical witness/clean correction controls; one at a time.
python nonjewel_ab.py prior-v32.zip Donor_Records.json target-directory
No market/client. Uses archived MODEL as reference. A downgrade may cease to be usable.
"""
from pathlib import Path
from xml.etree import ElementTree as ET
import argparse,copy,hashlib,json,zipfile,re
p=argparse.ArgumentParser(description=__doc__);p.add_argument('prior',type=Path);p.add_argument('donors',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
o=a.out;o.mkdir(exist_ok=True,parents=True);z=zipfile.ZipFile(a.prior)
m=[n for n in z.namelist() if n.endswith('/MP_S_M7.xml')];assert len(m)==1
raw=z.read(m[0]); x=ET.fromstring(raw);D=json.loads(a.donors.read_text())
a1=[
 ('Body60NoPDR','1','Cloak60Life'),('BootsHistorical','2','ElementalBoots'),('GlovesHistorical','3','VengeanceVise'),('HelmRG20','4','PlainRG20'),
 ('Wand6Greater','5','Ward6Greater'),('Wand6PerfectProjectile','5','Proj6Perfect'),('Wand5PerfectWard','5','Ward5Perfect'),
 ('Fireflower6Chakra126','6','Fireflower6Chakra126'),('Fireflower6Magnum102','6','Fireflower6Magnum102'),('Fireflower5Chakra','6','Fireflower5Chakra'),
 ('BeltHistorical','7','PainClasp'),('RingHistorical','8','DuskSpiral'),('BlackflameHistorical','9','Blackflame120_75'),('ShieldSunsplinter','13','Sunsplinter')]
def build(n,i,r):
 y=copy.deepcopy(x);y.find('Items/ItemSet').set('title','NJ_'+n)
 if i:
  tag=y.find(f"Items/Item[@id='{i}']");orig=tag.text.strip(); assert orig!=r
  tag.text=r.strip()
 y.find('Notes').text='Matched one-slot provenance control. Not build recommendation, exact market quote, or actual client. The original modeled but unverified reference receives only the one item switch. Failing attributes/caps guard means nonusable; report all consequences.'
 b=ET.tostring(y,encoding='utf8',xml_declaration=True)
 (o/(n+'.xml')).write_bytes(b)
 return {'fixture':n,'ref_member':m[0],'ref_sha':hashlib.sha256(raw).hexdigest(),'item_id':i,'replace_record_sha':hashlib.sha256(r.strip().encode()).hexdigest(),'output_sha':hashlib.sha256(b).hexdigest()}
ans=[build('Control',None,'')]
for n,i,k in a1:
 q=build(n,i,D[k]);ans.append(q|{'alternative':k})
(o/'nonjewel_manifest.json').write_text(json.dumps(ans,indent=2)+'\n')
print(len(ans))
