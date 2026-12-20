from create import *
rows=[];D=json.loads((root/'engine-live/src/TreeData/1_0/tree.json').read_text())['nodes']
for src in ['W002','W016','W023','W030','W037','W041','W044','W051']:
 for mode,minus,plus in [
 ('damage-path',[33397,53294,39594],[61977,61471,49153]),
 ('damage-regen-trade',[50609,14926,33397],[61977,61471,49153]),
 ('damage-cirel-trade',[21213,32764,33397],[61977,61471,49153]),
 ('large-damage',[33397,53294,39594,50609,14926],[61977,61471,49153,18822,13610])]:
  x=E.parse(w/'xml'/(src+'.xml')).getroot();s=x.find('Tree/Spec');ns=set(s.get('nodes').split(','))
  if not all(str(z)in ns for z in minus)or any(str(z)in ns for z in plus):continue
  if src in ['W044','W051']:adjust_attr(x,0,1)
  ns.difference_update(map(str,minus));ns.update(map(str,plus));s.set('nodes',','.join(sorted(ns,key=int)))
  at=x.find('Tree/Spec/Overrides/AttributeOverride')
  for k,v in at.attrib.items():at.set(k,','.join(t for t in v.split(',') if int(t)not in minus))
  id='Y%03d'%len(rows);(w/'xml'/(id+'.xml')).write_bytes(E.tostring(x));rows.append(dict(id=id,base=src,mode=('reward-' if src=='W041'else '')+mode,minus=minus,plus=plus,reauth='only respec experimental endgame clone; no campaign edits'))
(w/'phase7.json').write_text(json.dumps(rows,indent=1))
