from pathlib import Path as P
import xml.etree.ElementTree as E,itertools,json
w=P(__file__).resolve().parent;root=w.parent;scen=[]
def it(x,k):return x.find(f"Items/Item[@id='{k}']")
for src in ['N0062','N0066','N0067','L0073','L0084','N0006','N0002']:
 for mode in ['obs30','obs60','perf60']:
  x=E.parse(w/'xml'/(src+'.xml')).getroot()
  b=it(x,7);b.text=b.text.replace('{tags:attribute}+35 to Strength','{tags:conquerors_vampire_mod}20% increased bonuses gained from left Equipped Ring')
  r=it(x,8);s=r.text.splitlines();j=s.index('Implicits: 2');s[j]='Implicits: 3';s.insert(j+3,'{corrupted}{tags:damage}'+('30' if mode=='obs30'else '60')+'% increased Damage')
  if mode!='obs30':
   s=[l for l in s if l!='+125 to maximum Life'];assert not any('maximum Life' in l for l in s)
  r.text='\n'.join(s+['Corrupted',''])
  if mode=='perf60':
   orig=E.parse(root/'prior/Research/v2.1/Optimizer/Finalists/E0031.xml').getroot();it(x,5).text=it(orig,5).text
  nm=src+'-'+mode;fn=w/'xml'/('T'+nm+'.xml');fn.write_bytes(E.tostring(x));scen.append((fn.stem,src,mode))
(w/'phase4.json').write_text(json.dumps(scen))
