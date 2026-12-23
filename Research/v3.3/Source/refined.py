from replacements import *
from repair import plain_glove
def main():
 a=argparse.ArgumentParser();a.add_argument('--base',type=Path,required=True);a.add_argument('--xa',type=Path,required=True);a.add_argument('--exact',type=Path,required=True);a.add_argument('--out',type=Path,required=True);a=a.parse_args();a.out.mkdir(exist_ok=True)
 rec=json.loads(a.exact.read_text());rows=[]
 for base,short,ops in [
  ('V33_XA_6G_0V_CA6_Decay','0V_Touched',[(nats,False),(support_route,'life')]),
  ('V33_XA_6G_2V_CA6','2V_Touched',[(nats,False),(support_route,'life')]),
  ('V33_XA_6G_0V_CA6_Decay','0V_GloveWitness',[(nats,False),(support_route,'hard')]),
  ('V33_XA_6G_2V_CA6','2V_GloveWitness',[(nats,False),(support_route,'hard')]),
  ('V33_XA_6P_2V_CA6','2V_6P_WitnessDamage',[]),
 ]:
  x=load(a.xa/(base+'.xml'))
  for fn,*pars in ops:
   if fn is support_route:
    q=x.find('Tree/Spec');q.set('nodes',','.join(map(str,sorted(set(map(int,q.get('nodes').split(',')))-{56910,14926,50609}|{53294,39594,51248})))) if base.endswith('_Decay') else None
   fn(x,*pars)
  if ('Witness' in short):
   item(x,3).text='\n'+rec['VengeanceVise'].strip()+'\n'
   if 'Damage' not in short:capbank(x,'light')
  q=write(x,'V33_RF_'+short,a.out,[[fn.__name__,*p] for fn,*p in ops]);q.update({'base':base,'whole_glove':('VengeanceVise with Katla+Mannan/17% faster, v2.9 archived B29' if 'Witness' in short else None)});rows.append(q)
 (a.out/'manifest.json').write_text(json.dumps(rows,indent=2))
if __name__=='__main__':main()
