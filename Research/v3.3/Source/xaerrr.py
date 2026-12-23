from replacements import *
from repair import plain_glove,gemnotes,rub
def main():
 a=argparse.ArgumentParser();a.add_argument('--trials',type=Path,required=True);a.add_argument('--witnesses',type=Path,required=True);a.add_argument('--out',type=Path,required=True);a=a.parse_args();a.out.mkdir(parents=True,exist_ok=True)
 d=load(a.witnesses/'V33_D_Original.xml');raw=item(d,1).text.strip().encode();sha=hashlib.sha256(raw).hexdigest()
 dv=load(a.witnesses/'V33_D_Ganja6.xml');g65=item(dv,5).text.strip().encode()
 rows=[]
 def add(base,label,extra=()):
  x=load(a.witnesses/(base+'.xml')) if base.startswith(('V33_W','V33_D')) else load(a.trials/(base+'.xml'))
  replace_items(x,d,1);ops=[]
  for fn,*args in extra:fn(x,*args);ops.append([fn.__name__,*args])
  o=write(x,label,a.out,ops);o.update({'base':base,'whole_donor':{'item_xml_id':19,'archived_record':'G29_002_allcurrent #1 → XAERRR.19','record_sha256':sha}});rows.append(o)
 add('V33_W_6P_CA6','V33_XA_6P_CA6')
 add('V33_W_6G_CA6','V33_XA_6G_CA6')
 add('V33_W_5P_CA6','V33_XA_5P_CA6')
 add('V33_W_6P_2V_CA6','V33_XA_6P_2V_CA6')
 add('V33_W_6P_2V_CA6','V33_XA_6P_2V_CA6_Hard',[(support_route,'hard')])
 add('V33_W_6G_2V_CA6','V33_XA_6G_2V_CA6')
 add('V33_W_6G_2V_CA6','V33_XA_6G_2V_CA6_Hard',[(support_route,'hard')])
 for k in ('2V','0V'):
  add(f'V33_W_6G_{k}_CA6',f'V33_XA_6G_{k}_CA6_Decay',[(nats,False),(plain_glove,True),(support_route,'hard')])
  add(f'V33_W_6G_{k}_CA6',f'V33_XA_6G_{k}_CA6_Decay_LoBelt',[(nats,False),(plain_glove,True),(gemnotes,'ordinaryBelt'),(rub,19,20),(support_route,'hard')])
 (a.out/'manifest.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
