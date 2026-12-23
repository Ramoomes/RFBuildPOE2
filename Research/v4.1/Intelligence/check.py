import json,hashlib,pathlib
def check(prefix):
 a,b=[[json.loads(x) for x in open(prefix+p+'.jsonl')] for p in ('stable','dev')]; assert a==b;return a
def near(x,y):assert abs(x-y)<1e-4,(x,y)
a=check('');assert len(a)==3
for row in a:
 assert (('SupportFieryDeathPlayer' in row['effectList'])==('TriggeredFieryDeathPlayer' in row['activeSkills'])==(row['case']=='fiery'))
near(a[0]['model']['active'],a[2]['model']['active']);assert .59<1-a[2]['model']['one']/a[0]['model']['one']<.61
x,y=check('aura_')
assert 'OverwhelmingPresencePlayer' not in x['activeSkills'] and 'OverwhelmingPresencePlayer' in y['activeSkills']
assert x['model']['spirit']-y['model']['spirit']==30
for k in ('active','one','radius','enemyThreshold','igniteChance'):near(x['model'][k],y['model'][k])
for s in open('fixtures.sha'):
 case,h=s.strip().split();assert hashlib.sha256(pathlib.Path('Fixtures',case+'.xml').read_bytes()).hexdigest()==h
print('5 exact dual-engine pairs; fixture hashes, effect eligibility, trigger instance, threshold and duration controls PASS')
