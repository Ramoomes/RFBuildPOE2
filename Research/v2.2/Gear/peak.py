from create import *
l=[]
for code in ['N0062','N0063','N0066','N0067','N0068','N0069','N0002','N0012']:
 for mask in ['wide','compact'] if code not in ['N0068','N0069'] else ['wide']:
  for rb in ['none','obs30','obs60','perf60']:
   if code in ['N0066','N0067'] and mask=='wide':continue
   if code in ['N0062','N0063'] and mask=='compact':continue
   x=E.parse(w/'xml'/(code+'.xml')).getroot()
   if decl(x,'Eternal Flame II') is not None:swapgem(x,'Eternal Flame II','Ignite III')
   if mask=='compact' and decl(x,'Magnified Area II') is not None:swapgem(x,'Magnified Area II','Concentrated Area')
   if rb!='none':
    b=getit(x,7);b.text=b.text.replace('{tags:attribute}+35 to Strength','{tags:conquerors_vampire_mod}20% increased bonuses gained from left Equipped Ring')
    r=getit(x,8);s=r.text.splitlines();j=s.index('Implicits: 2');s[j]='Implicits: 3';s.insert(j+3,'{corrupted}{tags:damage}'+('30' if rb=='obs30' else '60')+'% increased Damage')
    if rb!='obs30':s=[ln for ln in s if '+125 to maximum Life' not in ln]
    r.text='\n'.join(s+['Corrupted',''])
    if rb=='perf60':getit(x,5).text=getit(E.parse(pr/'Research/v2.1/Optimizer/Finalists/E0031.xml').getroot(),5).text
   data=E.tostring(x);sha=hashlib.sha256(data).hexdigest()
   if sha in {v['sha'] for v in l}:continue
   name='U'+str(len(l)).zfill(3);(w/'xml'/(name+'.xml')).write_bytes(data);l.append(dict(id=name,base=code,mask=mask,rings=rb,sha=sha))
(w/'phase5.json').write_text(json.dumps(l,indent=1));print(len(l))
