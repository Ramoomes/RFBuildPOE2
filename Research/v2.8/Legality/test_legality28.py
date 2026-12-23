import json,unittest
from pathlib import Path
from item_legality28 import Catalog,Mod,audit_item,audit_build,cap_for,rolls_match,solve_cover,provenance,parse_log
def mods(*rows):return Catalog([('MOD',m) for m in rows])
def mod(id,group,side,lines,pool='Item',typ='ring',level=1,**kw):
    return dict(id=id,group=group,side=side,lines=lines,pool=pool,weightKey=[typ,'default'],weightVal=[1,0],level=level,**kw)
def base(name='Ring',typ='Ring',pool='Item',rows=(),**kw):
    return dict(rarity='RARE',pool=pool,type=typ,base=name,title='Fixture',baseId='base',baseTags={typ.casefold():True,'default':True},
                ilvl=82,runes=[],explicit=[{'line':l} if isinstance(l,str) else l for l in rows],maxRunes={},sockets=0,**kw)
class TestLegality(unittest.TestCase):
    def test_hybrid_counts_one(self):
        c=mods(mod('Hybrid','Hybrid','Suffix',['(18-22)% increased Mana Regeneration Rate','15% increased Light Radius']),
               mod('Fire','Fire','Suffix',['+(30-45)% to Fire Resistance']),
               mod('Chaos','Chaos','Suffix',['+(19-27)% to Chaos Resistance']))
        d=base(rows=['15% increased Light Radius','22% increased Mana Regeneration Rate','+45% to Fire Resistance','+27% to Chaos Resistance'])
        r=audit_item('',d,c)
        self.assertEqual(r['state'],'PASS')
        self.assertEqual(len(r['affixes']),3)
    def test_affix_cat_signed_and_negative_rolls(self):
        self.assertTrue(rolls_match('-2% chance','(-5--1)% chance'))
        self.assertFalse(rolls_match('+5% chance','(-5--1)% chance'))
        self.assertFalse(rolls_match('47 to Intelligence','+(31-33) to Intelligence',(1,1.22)))
        self.assertTrue(rolls_match('18% increased Light Radius','15% increased Light Radius',(1.2,)))
    def test_reading_crafted_id_from_pool(self):
        c=mods(mod('P','P','Prefix',['+2 to Life']),mod('S','S','Suffix',['+3 to Mana']))
        d=base(rows=[{'line':'+2 to Life','suffix':True},{'line':'+3 to Mana'}])
        r=audit_item('',d,c)
        self.assertEqual(r['state'],'UNVERIFIED')
        self.assertEqual(r['issues'][0]['rule'],'affix-tag-disagrees')
    def test_real_gloam_exception(self):
        self.assertEqual(cap_for(base(_base_implicit_lines=['-1 Prefix Modifier allowed','+1 Suffix Modifier allowed'])),(2,4))
        self.assertEqual(cap_for(base()),(3,3))
    def test_verified_serle(self):
        d=base()
        d.update(runes=["Serle's Triumph"],maxRunes={"Serle's Triumph":{}})
        self.assertEqual(cap_for(d),(3,4))
        d['maxRunes']={}
        self.assertEqual(cap_for(d),(3,3))
    def test_corrupted_jewel_special_hold(self):
        c=mods(*[mod(k,k,'Prefix',[f'{i}% increased '+k],pool='Jewel',typ='jewel') for i,k in [(5,'Fire'),(6,'Ignite'),(7,'Block')]])
        d=base(name='Ruby',typ='Jewel',pool='Jewel',rows=['5% increased Fire','6% increased Ignite','7% increased Block'])
        self.assertEqual(audit_item('',d,c)['state'],'ILLEGAL')
        d['corrupted']=True
        self.assertEqual(audit_item('',d,c)['state'],'UNVERIFIED')
    def test_jewel_legal_contmpt_exception(self):
        c=mods(*[mod(k,k,'Prefix',[f'{i}% increased '+k],pool='Jewel',typ='jewel') for i,k in [(5,'Fire'),(6,'Ignite'),(7,'Block')]],
          mod('CraftedJewelAdditionalPrefixAllowed','Allowed','Suffix',['+1 Prefix Modifier allowed'],pool='Jewel',typ='never',
              emotions=[{'color':'Ruby','radius':False,'name':'Potent Liquid Contempt'}]))
        d=base(name='Ruby',typ='Jewel',pool='Jewel',rows=['5% increased Fire','6% increased Ignite','7% increased Block',
            {'line':'+1 Prefix Modifier allowed','crafted':True,'fractured':True}])
        self.assertEqual(audit_item('',d,c)['state'],'PASS')
    def test_duplicate_group(self):
        c=mods(mod('A','Both','Suffix',['+1 to Life']),mod('B','Both','Suffix',['+3 to Mana']))
        d=base(rows=['+1 to Life','+3 to Mana'])
        self.assertEqual(audit_item('',d,c)['state'],'ILLEGAL')
    def test_invalid_unverified_base_never_pass(self):
        c=mods(mod('A','A','Suffix',['+1 to Life'],typ='belt'))
        self.assertEqual(audit_item('',base(rows=['+1 to Life']),c)['state'],'UNVERIFIED')
        self.assertEqual(audit_item('',{},c)['state'],'UNVERIFIED')
    def test_required_ilvl(self):
        c=mods(mod('A','A','Suffix',['+1 to Life'],level=83))
        rr=audit_item('',base(rows=['+1 to Life']),c)
        self.assertEqual(rr['state'],'UNVERIFIED')
        self.assertEqual(rr['issues'][0]['rule'],'item-level-tier-unverified')
    def test_legacy_unserialized_catalyst_not_false_overflow(self):
        c=mods(mod('B','B','Suffix',['+(13-16) to Intelligence']),mod('N','N','Suffix',['+(20-35)% to Fire Resistance']),
               mod('L','LightRadiusAndManaRegeneration','Suffix',['15% increased Light Radius','(18-22)% increased Mana Regeneration Rate']),
               mod('M','M','Suffix',['(24-30)% increased Mana Regeneration Rate']))
        d=base(rows=['+13 to Intelligence','+35% to Fire Resistance','18% increased Light Radius','26% increased Mana Regeneration Rate'])
        r=audit_item('',d,c)
        self.assertEqual(r['state'],'UNVERIFIED')
        self.assertTrue(any(z['rule']=='unserialized-catalyst-hybrid' for z in r['issues']))
    def test_fractured_desecrated_invalid(self):
        self.assertEqual(audit_item('{fractured}{desecrated}+20 to Life',base(),mods())['state'],'ILLEGAL')
    def test_native_resource_gates(self):
        d={'path':'test.xml','title':'L5','n':1,'level':5,'asc':9,'points':30,'nativeActive':0,
           'attributes':[1,2,3],'required':[5,2,3],'spirit':-1,'skills':[],'itemSlots':[]}
        r=audit_build(d,None,None,{}, {}, {},{'book_points':0})
        self.assertEqual(r['state'],'ILLEGAL')
        self.assertEqual({i['rule'] for i in r['issues']},{'attribute-budget','spirit-budget','ascendancy-cap','passive-point-budget'})
    def test_pinned_live_hybrid_plus_decay(self):
        here=Path(__file__).parent
        p=here/'catalog_v2.log'
        if not p.is_file(): self.skipTest('Run native catalogue export as documented')
        c=Catalog(parse_log(p)); self.assertGreater(len(c.mods),4200)
        self.assertIn('DecayInfluenceFasterDamagingAilments2',{r.id for r in c.mods if r.side=='Prefix'})
        self.assertIn('CorruptionUpgradeIntelligence1',{r.id for r in c.mods if r.side=='CorruptionUpgrade'})
if __name__=='__main__':unittest.main()
