from xml.etree import ElementTree as E
import unittest
import item_legality30 as x

def capacity(n, active='false', limit=2):
    i=E.Element('ItemSet')
    for k in n:E.SubElement(i,'Slot',name=f'Charm {k}',itemId='7',active=active)
    a=[];x.charm_capacity({'charmLimit':limit},i,a);return [y['rule'] for y in a]

class Gates(unittest.TestCase):
    def test_reject_highest_even_if_sparse(self):self.assertIn('charm-slot-capacity',capacity([1,3]))
    def test_reject_duplicate_entries(self):self.assertIn('charm-slot-capacity',capacity([1,1,2]))
    def test_no_belt_cap(self):self.assertEqual(capacity([1],limit=0),['charm-slot-capacity'])
    def test_valid_two_equipped(self):self.assertEqual(capacity([1,2]),[])
    def test_valid_three_only_if_other_slot(self):self.assertEqual(capacity([1,2,3],limit=3),[])
    def test_unverified_missing_native(self):self.assertEqual(capacity([2],limit=None),['charm-capacity-native-missing'])
    def test_active_not_permanent(self):self.assertEqual(capacity([1],'true'),['charm-active-conditional'])
    def test_lua_implicit_stale3(self):
        a=[];x.belt_implicit({'type':'Belt','rarity':'RARE','implicit':[{'line':'Has 3 Charm Slots'}]},a)
        self.assertEqual(a[0]['rule'],'belt-current-implicit-slot-cap')
    def test_belt_implicit_missing(self):
        a=[];x.belt_implicit({'type':'Belt','rarity':'RARE','implicit':[{'line':'34% increased Life Recovery from Flasks'}]},a)
        self.assertEqual(a[0]['rule'],'belt-slot-implicit-provenance')
    def test_belt_implicit_plural(self):
        a=[{'rule':'unknown-implicit','line':'Has 2 Charm Slots'}]
        x.belt_implicit({'type':'Belt','rarity':'RARE','implicit':[{'line':'Has 2 Charm Slots'}]},a);self.assertEqual(a,[])
    def test_source_rune_forbidden(self):
        a=[];x.source_rune_rules('Candlemaker',['Legacy of Candlemaker'],{},a);self.assertEqual(a[0]['severity'],'ILLEGAL')
    def test_other_rune_not_own(self):
        a=[];x.source_rune_rules('Blacksteel Gauntlets',['Legacy of Candlemaker'],{},a);self.assertEqual(a,[])
    def test_runeseeker_typed_soulcore(self):
        a=[];x.source_rune_rules("Runeseeker’s Call",['Fancy'],{'Fancy':{'kind':'Soul Core'}},a);self.assertEqual(a[0]['rule'],'runeseeker-rune-only')
    def test_runeseeker_perfect_valid(self):
        a=[];x.source_rune_rules("Runeseeker’s Call",['Perfect Desert Rune'],{'Perfect Desert Rune':{'kind':'Rune'}},a);self.assertEqual(a,[])

if __name__=='__main__':unittest.main()
