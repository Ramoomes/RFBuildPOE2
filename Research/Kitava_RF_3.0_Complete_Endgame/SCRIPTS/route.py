from options import *
route=[7960,33631,5088,49537,58016,25970,54911,17505,52106,10295,17885,16878,11572,32923,58215,9884,38696]
free=[5088,49537,58016,17505,52106,10295,54911,11572,32923,58215,9884,38696,52774,61534,4665,28774,54868]
def tree(l,kind='Value',asc=True):
 t=lv(xml('Best83'),l)
 if asc:add(t,[63401,48537])
 if kind=='Free':
  add(t,free[:l-83]);return t
 add(t,route[:l-83]);u=xml(kind+'99')
 for a in u.findall('.//Socket'):
  if a.get('nodeId')in ids(t):
   t.find('.//Sockets').append(cp(a));t.find('Items').append(cp(u.find('.//Item[@id="'+a.get('itemId')+'"]')))
 return t
def enchant(t,n):
 a=t.find('.//Item[@id="7"]');a.text=a.text.replace("Implicits: 1","Implicits: 2\n{enchant}Allocates "+n);a[:]=cp(list(xml("NewAm").find('.//Item[@id="7"]')));return t
def profile(l,kind='Value',asc=True,ench='',code='C2',rad='pace',fb='Fast',w='Ash',rabbit=False):
 t=weapon(tuned(tree(l,kind,asc),code,rad,fb),w,rabbit)
 if ench:enchant(t,ench)
 return t
if __name__=='__main__':
 for w in ['Ash','Sac','Palm']:
  for key,n in [('LS','Lay Siege'),('CS','Chakra of Sight'),('SB','Smoke Inhalation'),('Base',''),('AR','Arsonist')]:
   t=profile(85,asc=False,ench=n,w=w)
   for m in ['','_FB']:save(t,'opt_'+w+key+m,bool(m))
  for k in ['std','damage','pace']:
   t=profile(90,ench='Chakra of Sight',rad=k,w=w);save(t,'opt_'+w+k)
 for k in ['Low','Pro','Value','Trade','Free']:
  for l in [85,90,95,99,100]:
   t=profile(l,kind=k,asc=l>85);save(t,'path_'+k+str(l))
 for k in ['Asp','Afire','Achaos','MLS','MCS','MBO']:
  u=xml(k+'84' if k.startswith('M') else k);t=profile(90)
  a=t.find('.//Item[@id="31"]');v=u.find('.//Item[@id="31"]')
  if v is not None:
   a.text=v.text;save(t,'j_'+k)
 for n in ['Vitality I','Vitality II','Cannibalism II','Clarity I','Herbalism I'][:0]:
  t=profile(85,asc=False);s=skill(t,O);s[:]=s[:1];skill(t,'Radiance').append(gem(n));save(t,'legal_'+n.replace(' ',''))
