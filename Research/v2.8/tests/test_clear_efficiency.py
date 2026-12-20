from dataclasses import replace
from math import inf,isinf
import unittest
from clear_efficiency import Build,Scenario,simulate,single_windows,k_chance,measure

class Clear(unittest.TestCase):
    def setUp(self):
        self.b=Build('b',100,2,3)
        self.s=Scenario('s',1000,1,0,0,0,5,1,5,fixed_phase=0)
    def sim(self,b=None,s=None):
        return simulate(b or self.b,s or self.s,0)
    def test_single_window_oracle(self):
        self.assertEqual(single_windows(100,2,150,.5),(200,50,150,200,200,2))
        self.assertTrue(isinf(single_windows(100,2,201)[-1]))
        self.assertEqual(self.sim()['avg_dps'],40)
    def test_zero_chance(self):
        self.assertEqual(self.sim(s=replace(self.s,p0=0))['avg_dps'],0)
    def test_zero_radius(self):
        self.assertEqual(self.sim(b=replace(self.b,radius=0))['not_applied'],1)
    def test_guaranteed_contact_kill(self):
        a=self.sim(s=replace(self.s,hp=150))
        self.assertEqual(a['centre_kill'],1.5)
        self.assertEqual(a['kill_fraction'],1)
    def test_delay_and_miss(self):
        a=self.sim(s=replace(self.s,fixed_phase=1,hp=150))
        self.assertEqual(a['centre_kill'],2.5)
        a=self.sim(s=replace(self.s,velocity=10,fixed_phase=2))
        self.assertEqual(a['not_applied'],1)
    def test_resistance(self):
        self.assertAlmostEqual(self.sim(s=replace(self.s,chaos_res=.5))['avg_dps'],20.)
        self.assertAlmostEqual(self.sim(s=replace(self.s,fire_res=.5))['avg_dps'],40.)
    def test_no_competing_ignite_sum(self):
        a=self.sim(s=replace(self.s,period=.5,horizon=3))
        self.assertEqual(a['avg_dps'],100.)
    def test_snapshots_strongest_vs_expiry(self):
        b=replace(self.b,blind_rate=300,blind_duration=1)
        s=replace(self.s,period=1,horizon=2,blind_on=.5,blind_for=1)
        self.assertEqual(self.sim(b,s)['avg_dps'],200)
        self.assertEqual(self.sim(b,replace(s,rule='expiry'))['avg_dps'],100)
    def test_blind_time_not_application(self):
        b=replace(self.b,blind_rate=300,blind_duration=1)
        a=self.sim(b,replace(self.s,blind_on=.1,blind_for=4.8))
        self.assertEqual(a['applied_blind'],0)
    def test_mobless_boss_has_no_spread(self):
        self.assertEqual(self.sim(b=replace(self.b,spread_radius=10))['spreads'],0)
    def test_persistent_uncertainty(self):
        s=replace(self.s,p_model='threshold-linear',fire_roll=.5)
        self.assertEqual(k_chance(self.b,s),.1)
        self.assertEqual(k_chance(replace(self.b,chance_mult=2),s),.2)
        self.assertEqual(k_chance(self.b,replace(s,fire_roll=7)),1)
    def test_reproducibility_seed(self):
        s=replace(self.s,count=5,longitudinal=2,lateral=3,fixed_phase=None,p0=.7,period=1)
        self.assertEqual(measure(self.b,s,16),measure(self.b,s,16))
    def test_chaos_states_never_fire(self):
        a=self.sim(replace(self.b,despair=.1),replace(self.s,despair_on=True))
        c=self.sim(replace(self.b,dmg_type='fire',despair=.1),replace(self.s,despair_on=True))
        self.assertAlmostEqual(a['avg_dps'],44)
        self.assertAlmostEqual(c['avg_dps'],40)
    def test_wither_amplifies_fire_and_chaos_dot(self):
        s=replace(self.s,wither_cap=1,wither_interval=1)
        for damage_type in ('fire','chaos'):
            a=self.sim(replace(self.b,dmg_type=damage_type,wither_per_stack=.05),s)
            self.assertAlmostEqual(a['avg_dps'],41)
    def test_spread_is_not_infinite_inside_chain(self):
        b=replace(self.b,radius=.1,spread_radius=20,spread_period=.5)
        s=replace(self.s,count=4,lateral=1,longitudinal=1)
        a=self.sim(b,s)
        self.assertEqual(a['direct_apps'],1)
        self.assertEqual(a['spreads'],3)
    def test_nonhit_threshold_requires_distinct_checks(self):
        s=replace(self.s,p_model='nonhit-threshold',period=1,pulse_flammability=.20)
        self.assertEqual(self.sim(s=s)['centre_first'],2.)
        self.assertEqual(self.sim(s=replace(s,pulse_flammability=.25))['centre_first'],1.)
    def test_stacks_expire_strictly(self):
        s=replace(self.s,p_model='nonhit-threshold',period=4,pulse_flammability=.20,horizon=15)
        self.assertEqual(self.sim(s=s)['not_applied'],1)
        self.assertEqual(self.sim(s=replace(s,flammability_window=8.1))['centre_first'],8.)
    def test_external_eligible_hit_advances_threshold(self):
        s=replace(self.s,p_model='nonhit-threshold',period=1,pulse_flammability=.20,
                  external_fire_hit_period=1.,external_fire_p_add=.1)
        self.assertEqual(self.sim(s=s)['centre_first'],1.)
    def test_known_probability_of_random_phase(self):
        from ignite_windows import threshold_before
        self.assertEqual(threshold_before(2.5,1.,.20),.5)
        self.assertEqual(threshold_before(20,4.,.20),0)
if __name__=='__main__':unittest.main()
