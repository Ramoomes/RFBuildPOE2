from replacements import *
def main():
 a=argparse.ArgumentParser();a.add_argument('--base',type=Path,required=True);a.add_argument('--out',type=Path,required=True);a=a.parse_args();a.out.mkdir(exist_ok=True)
 rows=[]
 for b in ['V33_P_0V_Decay','V33_P_2V_Decay','V33_P_5G_Decay','V33_P_0V_Glove','V33_P_2V_Glove']:
  for rk in ('hard','life'):
   x=load(a.base/(b+'.xml'));support_route(x,rk);q=write(x,b+'_Protect_'+rk,a.out,[[support_route.__name__,rk]]);q['base']=b;rows.append(q)
 (a.out/'manifest.json').write_text(json.dumps(rows,indent=2))
if __name__=='__main__':main()
