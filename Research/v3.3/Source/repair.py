from replacements import *
def plain_glove(x,decay=False):
 # A free ordinary suffix is filled with resistance, no crafted/socket-effect/curse/etc.
 it=item(x,3)
 t=it.text;t=t.replace('Sockets: S S','Sockets: S').replace('{enchant}{rune}+144 to maximum Life','').replace('Rune: Perfect Body Rune\n','').replace('{crafted}60% increased effect of Socketed Augment Items\n','').replace('27% increased Curse Magnitudes\n','').replace('{suffix}30% increased Duration of Damaging Ailments on Enemies\n','').replace('Corrupted\n','')
 if decay:
  t=t.replace('Implicits: 3','Implicits: 2');t=t.replace('50% increased Ignite Magnitude','38% increased Ignite Magnitude').replace('32% increased Magnitude','27% increased Magnitude')
 else:
  t=t.replace('Implicits: 3','Implicits: 1').replace('Rune: Katla\'s Gloom','Rune: Greater Body Rune').replace('{enchant}{rune}Bonded: 40% reduced Effect of Non-Damaging Ailments on you\n{enchant}{rune}Can roll Decay modifiers','{enchant}{rune}+75 to maximum Life').replace('{tags:fire}50% increased Ignite Magnitude\n','').replace('32% increased Magnitude of Ailments you inflict\n','')
 t=t.replace('\n\n','\n');assert t.strip().endswith('159 to maximum Life') or (decay and t.strip().endswith('Ailments you inflict'))
 it.text=t+'{suffix}{tags:elemental_resistance,lightning_resistance,elemental,lightning,resistance}+39% to Lightning Resistance\n{suffix}{tags:cold,cold_resistance,elemental,elemental_resistance,resistance}+39% to Cold Resistance\n{suffix}{tags:chaos_resistance,chaos,resistance}+26% to Chaos Resistance\n'
def rub(x,*ids):
 for i in ids:rare(x,i,'sustain')
def gemnotes(x,action):
 if action=='coldLight':
  capbank(x,'light')
 elif action=='shieldStrInt':
  rep(x,13,'{suffix}{tags:attribute}+33 to Strength','{suffix}{tags:attribute}+33 to Intelligence')
 elif action=='bootsLight':
  rep(x,2,'{tags:chaos,chaos_resistance,resistance}+26% to Chaos Resistance','{suffix}{tags:elemental_resistance,lightning_resistance,elemental,lightning,resistance}+39% to Lightning Resistance')
 elif action=='ordinaryBelt':
  rep(x,7,'+5% to Maximum Fire Resistance','+3% to Maximum Fire Resistance')
 elif action=='plainBelt':
  rep(x,7,'{corrupted}{tags:elemental_resistance,fire_resistance,upgraded_corruption_mod,elemental,fire,resistance}+5% to Maximum Fire Resistance\n','');rep(x,7,'Implicits: 3','Implicits: 2');rep(x,7,'\nCorrupted\n','\n')
 else: raise ValueError(action)
def run():
 a=argparse.ArgumentParser();a.add_argument('--trials',type=Path,required=True);a.add_argument('--out',type=Path,required=True);a=a.parse_args();a.out.mkdir(parents=True,exist_ok=True)
 rows=[]
 def fold(b,id,*ops):
  x=load(a.trials/(b+'.xml'));p=[]
  for fn,*args in ops:p.append([fn.__name__,*args]);fn(x,*args)
  row=write(x,id,a.out,p);row['base']=b;rows.append(row)
 for tag,base in [('2V','V33_2V6G_Natural'),('0V','V33_0V6G_Natural'),('5G','V33_0V5G_Natural')]:
  fold(base,'V33_P_'+tag+'_Glove', (plain_glove,False))
  fold(base,'V33_P_'+tag+'_Decay',(plain_glove,True))
  fold(base,'V33_P_'+tag+'_Decay4',(plain_glove,True),(amu,4),(bankring,), (support_route,'hard'))
  fold(base,'V33_P_'+tag+'_Decay4LoBelt',(plain_glove,True),(amu,4),(bankring,), (gemnotes,'ordinaryBelt'),(rub,19,20),(support_route,'hard'))
  fold(base,'V33_P_'+tag+'_Decay4PlainBelt',(plain_glove,True),(amu,4),(bankring,), (gemnotes,'plainBelt'),(rub,19,20,24,15,17),(support_route,'hard'))
 (a.out/'manifest.json').write_text(json.dumps(rows,indent=2))
if __name__=='__main__':run()
