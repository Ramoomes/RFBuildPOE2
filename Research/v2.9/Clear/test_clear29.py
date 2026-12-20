from dataclasses import replace
from clear29 import *
import unittest

B=Build('fixture',100.,4.,3.7)
S=Scenario('fixture',2000.,1.,.26,horizon=12.)
class TestClear(unittest.TestCase):
    def test_50_threshold(self):
        self.assertEqual(first_checks(.5),1)
        self.assertEqual(first_checks(.25),2)
        self.assertEqual(first_checks(.249999),3)
    def test_no_independent_chance(self):
        self.assertEqual(simulate(B,S,7,phase=.2)['centre_first_delay'],1.2)
        self.assertEqual(simulate(B,S,3,phase=.2)['centre_first_delay'],1.2)
    def test_zero_base_of_check_only(self):
        self.assertEqual(simulate(B,replace(S,mode='external-only'),7,phase=.2)['centre_first_delay'],math.inf)
    def test_exact_finite_delay(self):
        self.assertEqual(first_checks(.2,period=3.),3)
        self.assertTrue(math.isinf(first_checks(.2,period=4.)))
    def test_strict_independent_stack_expiry(self):
        row=simulate(B,replace(S,chip=.25,period=8.,horizon=21.),7,phase=.2)
        self.assertEqual(row['centre_first_delay'],math.inf)
    def test_pulse_after_exit_stops(self):
        row=simulate(B,replace(S,exposure=1.),7,phase=.2)
        self.assertEqual(row['direct_applications'],0)
    def test_finish_after_exit_and_ttk(self):
        row=simulate(B,replace(S,exposure=1.3,hp=100.),7,phase=.2)
        self.assertAlmostEqual(row['centre_ttk_entry'],2.2)
        self.assertEqual(row['kill_fraction'],1.)
    def test_stage_damage_windows_different(self):
        row=simulate(B,replace(S,exposure=1.3),7,phase=.2)
        self.assertAlmostEqual(row['center_enter_2p0'],80.)
        self.assertAlmostEqual(row['center_after_apply_2p0'],200.)
        self.assertAlmostEqual(row['center_enter_0p5'],0.)
        self.assertAlmostEqual(row['center_after_apply_0p5'],50.)
    def test_window_clamped_to_hp(self):
        row=simulate(B,replace(S,hp=25.),7,phase=.2)
        self.assertAlmostEqual(row['center_after_apply_0p5'],25.)
    def test_window_clamped_to_duration_of_one(self):
        row=measure(replace(B,duration=.2),S,1)
        self.assertAlmostEqual(row['first_full_after_5p0'],20.)
    def test_shortening_contact_sacrifices_application(self):
        slow=simulate(B,replace(S,speed=5.),7,phase=.5)
        fast=simulate(B,replace(S,speed=15.),7,phase=.5)
        self.assertGreater(slow['centre_contact'],fast['centre_contact'])
        self.assertEqual(fast['applied_fraction'],0.)
    def test_geometry_full_and_tangent_chord(self):
        self.assertAlmostEqual(intervals(4.4,5.,0.,0.,6.,1.,12.)[0][1]-intervals(4.4,5.,0.,0.,6.,1.,12.)[0][0],1.76)
        self.assertFalse(intervals(4.4,5.,0.,4.4,6.,1.,12.))
    def test_out_of_range(self):
        self.assertFalse(intervals(4.4,5.,0.,4.5,6.,1.,12.))
    def test_relative_threshold_control(self):
        row=simulate(B,replace(S,target_threshold=2.,exposure=1.9),7,phase=.2)
        self.assertEqual(row['applied_fraction'],0.)
    def test_resistance_arm_independence(self):
        common=simulate(B,S,7,phase=.2)
        chaos=simulate(B,replace(S,dot_mult=.6),7,phase=.2)
        self.assertEqual(common['centre_first_delay'],chaos['centre_first_delay'])
        self.assertAlmostEqual(chaos['damage_over_horizon']/common['damage_over_horizon'],.6)
        fire_alt=simulate(B,replace(S,fire_coeff=.6),7,phase=.2)
        self.assertGreater(fire_alt['centre_first_delay'],chaos['centre_first_delay'])
    def test_reentry_alternatives(self):
        seq=replace(S,exposure=1.0,repeat=True,repeat_pause=2.)
        self.assertAlmostEqual(simulate(B,seq,7,phase=.2)['centre_first_delay'],3.2)
        self.assertTrue(math.isinf(simulate(B,replace(seq,mode='reset-on-exit'),7,phase=.2)['centre_first_delay']))
    def test_decay_is_sensitivity_branch(self):
        row=simulate(B,replace(S,mode='leaky',half_life=.3,horizon=20.),7,phase=.2)
        self.assertEqual(row['centre_first_delay'],math.inf)
    def test_outside_source_only_no_direct_damage(self):
        row=simulate(B,replace(S,mode='external-only',external_hit_times=(.1,1.1),external_chip=.25),7,phase=.2)
        self.assertAlmostEqual(row['centre_first_delay'],1.2)
        self.assertAlmostEqual(row['center_enter_1p0'],0.)
    def test_no_double_competing_ignites(self):
        row=simulate(B,S,7,phase=.2)
        self.assertLessEqual(row['center_after_apply_5p0'],500.+EPS)
    def test_found_sample_versus_success_rate(self):
        row=measure(B,replace(S,chip=.19,exposure=1.2),8)
        self.assertEqual(row['centre_first_delay_sample_fraction'],0.)
        self.assertEqual(row['centre_first_delay'],'')
    def test_analytic_vs_grid(self):
        x=replace(S,exposure=1.45)
        sim=sum(simulate(B,x,3,phase=(n+.5)/200)['applied_fraction'] for n in range(200))/200
        self.assertAlmostEqual(sim,contact_cdf(1.45,.26,1.))
    def test_analytic_single_check_saturation(self):
        self.assertEqual(contact_cdf(2.,.5,1.),contact_cdf(2.,.9,1.))
        self.assertAlmostEqual(contact_cdf(.5,.5,1.),.5)
    def test_invalid_zero_exposure(self):
        with self.assertRaises(ValueError):simulate(B,replace(S,exposure=0.),7)
    def test_rng_repeatable(self):
        s=replace(S,count=12,speed=5.5)
        self.assertEqual(simulate(B,s,42),simulate(B,s,42))
if __name__=='__main__':unittest.main()
