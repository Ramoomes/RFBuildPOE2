"""Preserve catalyst, special quality and unique fields absent from ordinary Quality. XML tells intended model, not craft/market."""
import csv,sys,zipfile,xml.etree.ElementTree as ET,hashlib
from pathlib import Path
from build_economy import write
def sidecars(arc,out):
 z=zipfile.ZipFile(arc);rows=list(csv.DictReader((out/'Public_Item_Registry.csv').open()));a=[]
 for row in rows:
  root=ET.fromstring(z.read(row['source']));il=root.find('Items')
  for it in il.findall('Item'):
   raw='\n'.join(s.strip() for s in it.text.strip().splitlines() if s.strip());sig=hashlib.sha256(raw.encode()).hexdigest()
   if sig!=row['sha256_canonical_item']:continue
   meta={s.split(': ',1)[0]:s.split(': ',1)[1] for s in raw.splitlines() if ': ' in s}
   cols={field:meta.get(field,'NOT_EXPORTED') for field in ['Quality','Catalyst','CatalystQuality','Base Type Id','LevelReq','Item Level']}
   a.append(dict(profile=row['profile'],slot=row['slot'],signature=sig,**cols,provenance='raw PoB record; ordinary Quality and CatalystQuality are separate fields; do not add or apply catalyst again to pre-scaled rows',exact_price='UNKNOWN'))
   break
 assert len(a)==len(rows);assert any(r['CatalystQuality']=='45' and r['Catalyst']=="Xoph's" for r in a)
 write(out/'Special_Quality.csv',a);print('equipped rows',len(a),'with catalyst',sum(r['Catalyst']!='NOT_EXPORTED' for r in a))
if __name__=='__main__':sidecars(Path(sys.argv[1]),Path(sys.argv[2]))
