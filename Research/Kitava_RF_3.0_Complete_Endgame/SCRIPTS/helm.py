from route import *
for l in (90,100):
 for spirit in (0,22):
  t=profile(l,ench='Lay Siege',code='C1 V2' if spirit else 'C2')
  a=t.find('.//Item[@id="9"]')
  a.text=a.text.replace('Level 19 Radiance','Level 20 Radiance')
  a.text=re.sub(r"(?m)^(Unique ID: .*|Item Level: 82)\n","",a.text)
  if spirit:
   a.text=a.text.replace('Implicits: 4','Implicits: 5\n{corrupted}+22 to Spirit')+'\nCorrupted'
   for m in a:m.set('id',str(int(m.get('id'))+1))
  save(t,('Spirit'if spirit else 'Helm')+str(l),trial=False)
