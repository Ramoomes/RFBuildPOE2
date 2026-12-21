"""Use each archived observed item as a whole item. Never reconstruct an observed roll from multiple donors."""
from replacements import *
import io
def main():
 a=argparse.ArgumentParser();a.add_argument('--mp',required=True,type=Path);a.add_argument('--v30',required=True,type=Path);a.add_argument('--out',required=True,type=Path);a=a.parse_args();a.out.mkdir(parents=True,exist_ok=True)
 with zipfile.ZipFile(a.v30) as z:
  inner=next(n for n in z.namelist() if n.endswith('Kitava_RF_v2.9_full.zip'))
  with zipfile.ZipFile(io.BytesIO(z.read(inner))) as f:
   raw=f.read('Research/v2.9/Legality/Public_Exact_Item_Observations.json');d=f.read('Research/v2.9/Primary/Selected_XML/G29_002_allcurrent.xml')
 ledger=json.loads(raw); look={(o['source'].split('/')[-1],o['item_xml_id']):o for o in ledger['observed']}
 d_x=ET.fromstring(d); s=load(a.mp/'MP_S_M7.xml')
 source_record=next(z for z in ledger['exact_donor_checks'] if z['id']=='G29_002_allcurrent')
 g_sha=hashlib.sha256(d).hexdigest()
 G='Runeseeker-Ganja.xml';M='MEK-Live.xml';K='KallGriefedHimself-Live.xml'
 CLO=(1,G,17);G6=(5,G,11);P6=(5,M,15);P5=(5,K,8);A6=(6,M,6);A5=(6,G,18);AK=(6,K,7)
 rows=[]
 def add(x,id,replace=(),ordinary=()):
  x=copy.deepcopy(x);eq=[]
  for r in replace:
   dst=r[0];it=item(x,dst);assert it is not None,(id,dst)
   if len(r)==3:
    p=look[(r[1],r[2])];it.text='\n'+p['exact_record']+'\n'
    eq.append(dict(id=dst,type='whole historical observed item',archive=p['source'],item_xml_id=p['item_xml_id'],character_sha256=p['file_sha256'],item_normalized_sha256=p['item_normalized_sha256']))
   else:
    sid=r[1];it.text=item(d_x,sid).text
    p=next(k for k in source_record['sources'] if k['id']==sid);assert p['pass_'];assert hashlib.sha256(it.text.strip().encode()).hexdigest()==p['normalized_sha']
    eq.append(dict(id=dst,type='whole historical observed item',archive='G29_002_allcurrent donor edition',G29_archive_raw_sha256=g_sha,source_evidence=p['evidence'],character_sha256=p['source_xml_sha256'],item_normalized_sha256=p['normalized_sha']))
  ops=[]
  for fn,*args in ordinary:fn(x,*args);ops.append([fn.__name__,*args])
  row=write(x,id,a.out,ops);row['exact_replacements']=eq;rows.append(row)
 V=(voice,2);NV=(voice,0);N=(nats,False);NC=(nats,True)
 c=(capbank,'cold');rt=(ringchaos,);hard=(support_route,'hard'); rr=(support_route,'recovery')
 add(s,'V33_W_Cloak', [CLO])
 add(s,'V33_W_MEK6', [A6])
 add(s,'V33_W_Kall6', [AK])
 add(s,'V33_W_Ganja5', [A5])
 add(s,'V33_W_MEK6P', [P6])
 add(s,'V33_W_Kall5P', [P5])
 for tag,wat in [('6P',P6),('6G',G6),('5P',P5)]:
  add(s,'V33_W_'+tag+'_CA6',[wat,CLO,A6])
  add(s,'V33_W_'+tag+'_CA6_Hard',[wat,CLO,A6],[hard])
  add(s,'V33_W_'+tag+'_2V_CA6',[wat,CLO,A6],[V])
  add(s,'V33_W_'+tag+'_2V_CA6_Natural',[wat,CLO,A6],[V,N,c,rt])
  add(s,'V33_W_'+tag+'_0V_CA6',[wat,CLO,A6],[NV])
  add(s,'V33_W_'+tag+'_0V_CA6_Natural',[wat,CLO,A6],[NV,N,c,rt])
 # Whole-item donor mosaics, not evidence one character owned the mosaic or a fresh listing.
 add(d_x,'V33_D_Original')
 add(d_x,'V33_D_GanjaCloakMEK',[CLO,A6])
 add(d_x,'V33_D_MEK6P',[CLO,A6,P6])
 add(d_x,'V33_D_Ganja6',[CLO,A6,G6])
 add(d_x,'V33_D_Kall5',[CLO,A6,P5])
 add(d_x,'V33_D_GanjaFiveAmulet',[CLO,A5,G6])
 add(d_x,'V33_D_GanjaAndPinkShield',[CLO,A6,G6,(13,13)])
 # Selected exact item drops on same research defence frame, retaining all unmatched HOLD in item slots.
 for label,did in [('Boots',2),('Gloves',3),('Helmet',4),('Belt',7),('Ring',8),('Blackflame',9),('Heart',15),('Mega',16),('Dark',17),('Pale',18)]:
  add(s,'V33_W_D'+label,[(did,did)])
 add(s,'V33_W_2V_DNatural',[G6,A6,CLO,*( (i,i) for i in (2,3,4,7,8,9,15,16,17,18,19,20,22,23,24))],[V])
 (a.out/'manifest.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
