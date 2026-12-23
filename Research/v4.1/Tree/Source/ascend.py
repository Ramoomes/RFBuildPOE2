"""Prepare equal-budget controlled white-body Smith alternatives on the frozen skill/tree inputs."""
import xml.etree.ElementTree as X,csv,json,hashlib,sys,itertools
from pathlib import Path
W=Path(__file__).resolve().parent; pos=Path(sys.argv[1]);R=Path(sys.argv[2]);out=W/'private_asc';out.mkdir(exist_ok=True)
data={int(a['id']):a for a in csv.DictReader((R/'Research/v2.2/Ascendancy/All_Smith_Nodes.csv').open())};root=5852; MW=9988; coal=[14960,57959]; forged=coal+[63401,48537];t,m,l,e,i,f,h,u=61039,9997,8525,60913,110,13772,25438,22908
groups={2:[coal,[t,m],[m,l],[t,l]],4:[coal+[t,m],coal+[t,l],coal+[l,m],[t,m,l,e],[t,m,l,i],[t,m,l,u],forged],6:[coal+[t,m,l,e],coal+[t,m,l,h],coal+[t,m,l,u],coal+[t,m,e,i],forged+[m,l]],8:[coal+[t,m,l,e,i,h],coal+[t,m,l,e,u,f],forged+[t,m,l,e],forged+[m,l,e,i],forged+[m,l,e,h],forged+[m,l,e,u],forged+[m,l,e,f]]}
M=[]
for lev in (45,50,55,60,65,70,75,80,85,90):
 matches=list(pos.rglob(f'Kitava-v41-L{lev:03}.xml'));assert len(matches)==1
 orig=X.parse(matches[0]).getroot();spec=orig.find('Tree/Spec');old={int(a) for a in spec.get('nodes').split(',')};base=sum(int(data[i]['points']) for i in old&data.keys());tests={base}
 if lev==45:tests.add(2)
 for paid in sorted(tests):
  for k,ids in enumerate([list((old&data.keys())-{root,MW})]+groups[paid]):
   if len(set(ids))!=paid:continue
   nodes={root,*ids}
   if any(data[j]['parent']==str(MW) for j in ids):nodes.add(MW)
   assert all(int(data[j]['parent']) in nodes for j in nodes if j!=root)
   x=X.fromstring(X.tostring(orig));s=x.find('Tree/Spec');s.set('nodes',','.join(map(str,sorted(old-data.keys()|nodes))));key=f'L{lev:03}_ASC{paid}_{k:02}';b=X.tostring(x,encoding='utf-8',xml_declaration=True);(out/f'{key}.xml').write_bytes(b);M.append(dict(id=key,level=lev,points=paid,nodes=sorted(nodes),names=' / '.join(data[i]['name'] for i in ids),sha256=hashlib.sha256(b).hexdigest()))
(W/'asc_manifest.json').write_text(json.dumps(M,indent=1));print(len(M))
