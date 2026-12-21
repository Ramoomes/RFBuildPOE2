from replacements import *
from repair import plain_glove,gemnotes,rub
def main():
 a=argparse.ArgumentParser();a.add_argument('--trials',type=Path,required=True);a.add_argument('--witnesses',type=Path,required=True);a.add_argument('--v31',type=Path,required=True);a.add_argument('--out',type=Path,required=True);a=a.parse_args();a.out.mkdir(parents=True,exist_ok=True)
 with zipfile.ZipFile(a.v31) as z:
  raw=z.read('Presets/v3.1/BR31_R29_Witness6G.xml');q=ET.fromstring(raw);sha=hashlib.sha256(raw).hexdigest()
 rows=[]
 def add(base,label,wept=(),extra=()):
  ip=a.witnesses if base.startswith(('V33_W','V33_D')) else a.trials
  x=load(ip/(base+'.xml'))
  for i in wept:replace_items(x,q,i)
  ops=[]
  for fn,*args in extra:fn(x,*args);ops.append([fn.__name__,*args])
  o=write(x,label,a.out,ops);o.update({'base':base,'whole_v31_donors':list(wept),'source_proof':{'file':'Presets/v3.1/BR31_R29_Witness6G.xml','file_sha256':sha,'item_ids':{i:hashlib.sha256(item(q,i).text.strip().encode()).hexdigest() for i in wept}}});rows.append(o)
 for base,key in [('V33_W_6P_2V_CA6','2V6P_Exact'),('V33_W_6G_2V_CA6','2V6G_Exact'),('V33_W_6G_0V_CA6','0V6G_Exact'),('V33_D_Ganja6','AllDonors')]:
  v=() if '0V' in key else (21,)
  add(base,'V33_DF_'+key+'_Shield', (*v,13))
  add(base,'V33_DF_'+key+'_RingShield', (*v,8,13),[(support_route,'area')] if not key=='AllDonors' else [])
  add(base,'V33_DF_'+key+'_BeltRingShield', (*v,7,8,13),[(support_route,'area'),(rub,19,20,24)] if not key=='AllDonors' else [])
 for base,tag in [('V33_2V6G_Natural','2V6G'),('V33_0V6G_Natural','0V6G')]:
  v=() if '0V' in tag else (21,)
  add(base,'V33_DF_'+tag+'_RG_KeepRing', (*v,4),[(plain_glove,True),(gemnotes,'shieldStrInt'),(support_route,'hard')])
  add(base,'V33_DF_'+tag+'_HalfDonor', (*v,4,8,13),[(plain_glove,True),(support_route,'area')])
 (a.out/'manifest.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
