from create import *
nd=json.loads((root/'engine-live/src/TreeData/1_0/tree.json').read_text())['nodes']; gr={k:set() for k in nd}
for k,t in nd.items():
 for c in t['connections']:
  z=str(c['id'])
  if z in gr:gr[k].add(z);gr[z].add(k)
output=[]
for b in ['U002','U003','U010','U011','U014','U015','N0002','N0012']:
 for mode,minus,plus in [('free-fast',[8600],[36325]),('free-damage',[8600],[15580]),('free-fast-damage',[8600,30704],[36325,15580]),('trade-block',[6133,8600,30704],[36325,15580,13610]),('reward-only',[],[36325]),('reward-fast-damage',[8600],[36325,15580]),('reward-max',[8600,30704],[36325,15580,13610])]:
  x=E.parse(w/'xml'/(b+'.xml')).getroot();s=x.find('Tree/Spec');aset=set(s.get('nodes').split(','))
  assert all(str(z) in aset for z in minus)
  for z in minus:aset.remove(str(z))
  for z in plus:
   assert (gr[str(z)] & aset) and str(z) not in aset,(z,plus);aset.add(str(z))
  if len(plus)-len(minus)==1:E.SubElement(x.find('Config/ConfigSet'),'CustomModifierBlock',title='League-only Martyr passive point: conditional on permanent character reward',enabled='true').text='Grants 1 Passive Skill Point'
  s.set('nodes',','.join(sorted(aset,key=int)))
  attr=x.find('Tree/Spec/Overrides/AttributeOverride')
  for k,v in attr.attrib.items():attr.set(k,','.join(t for t in v.split(',')if int(t) not in minus))
  id='W%03d'%len(output); (w/'xml'/(id+'.xml')).write_bytes(E.tostring(x));output.append(dict(id=id,base=b,mode=mode,minus=minus,plus=plus))
(w/'phase6.json').write_text(json.dumps(output,indent=1))
