"""Build the reproducible economic ladder, with price/access kept orthogonal to model values."""
import argparse,csv,hashlib,io,json,zipfile
from pathlib import Path
from quote33 import rows_csv
def generate(v31,prior_arch,economy,out,late_path=None):
    z=zipfile.ZipFile(v31)
    ladder={r['id']:r for r in csv.DictReader(io.StringIO(z.read('Research/v3.1/Ladder/Bridge_Ladder.csv').decode()))}
    five={r['id']:r for r in csv.DictReader(io.StringIO(z.read('Research/v3.1/Ladder/True5_Native.csv').decode()))}
    mp={r['id']:r for r in csv.DictReader(prior_arch.open())}
    late={r['id']:r for r in csv.DictReader(late_path.open())} if late_path and late_path.is_file() else {}
    new={r['id']:r for r in csv.DictReader((economy/'Mid_Grid_Results.csv').open())}
    quotes={(r['material_basket'],r['coin']):r for r in csv.DictReader((economy/'Material_Baskets.csv').open()) if r['utc_hour'].startswith('2026-12-21T15')}
    def bridge(id):
        a=ladder[id]
        return dict(model=a['corrected_active'],native=a['native_active'],one_ignite=a['one_ignite'],ignite_s=a['ignite_s'],depleted=a['depleted_physical'],ehp=a['ehp'],regen=a['recovery'],radius=a['radius'],resists=a['resists'],pin='v3.1 pinned Stable/Dev',eligibility='v3.1 structural '+a['item_build_state']+'; does not confer co-occurrence proof')
    def true5(id):
        a=five[id]
        return dict(model=a['model'],native=a['native'],one_ignite=a['one'],ignite_s=a['time'],depleted=a['dry'],ehp=a['ehp'],regen=a['regen'],radius=a['rad'],resists=a['res'],pin='v3.1 pinned Stable/Dev',eligibility=a['craftability'])
    def current(id):
        if id not in new:return None
        a=new[id]
        if a['parity']!='STABLE_DEV_EXACT' or a['req_pass']!='True' or a['runegate']:return None
        return dict(model=a['model'],native=a['native'],one_ignite=a['one_ignite'],ignite_s=a['ignite_s'],depleted=a['dry'],ehp=a['ehp'],regen=a['regen'],radius=a['radius'],resists=a['res'],pin='v3.3 pinned Stable/Dev',eligibility=a['legality'])
    def master(id):
        a=mp[id]
        return dict(model=a['model_applied'],native=a['native_applied'],one_ignite=a['model_one_ignite'],ignite_s=a['duration'],depleted=a['dryPhys'],ehp=a['ehp'],regen=a['regen'],radius=a['radius'],resists=a['resists'],pin='v3.2 pinned Stable/Dev',eligibility='HOLD: exact item/craft combinations absent')
    def late_variant(id):
        if id not in late:return None
        a=late[id]
        return dict(model=a['model_active'],native=a['native_active'],one_ignite=a['one_ignite'],ignite_s=a['duration'],depleted=a['dry_phys'],ehp=a['ehp'],regen=a['regen'],radius=a['radiance_radius'],resists=a['resists'],pin='v3.3 Architecture; see its own engine/provenance proof',eligibility=a['observational_status'])
    def chooser(kind,id):
        return dict(bridge=bridge,true5=true5,current=current,master=master,late=late_variant)[kind](id)
    rows=[]
    def add(target,id,kind,material,items,next_,hold):
        data=chooser(kind,id) if kind else dict(model='',native='',one_ignite='',ignite_s='',depleted='',ehp='',regen='',radius='',resists='',pin='',eligibility='REQUIRED: NEW EVIDENCE OR ARCHITECTURE')
        if not data:return
        paid=quotes[(material,'Chaos')] if material else {}
        rows.append(dict(target=target,profile=id,**data,threshold_met=float(data['model'])>=target if data['model'] else 'NO_CONFIRMED_PROFILE',market_material_subset=material,market_material_chaos=paid.get('complete_materials_subtotal',''),market_input_utc=paid.get('utc_hour',''),finished_gear_ask='UNKNOWN',total_cost='HOLD',game='UNMEASURED',search_criteria_target_build_items=items,follow_in_order=next_,key_hold=hold))
    mantle='Do not buy until actual Freeze/Cold/Lightning/Chaos/caps and total defense are checked; no forced switch from campaign.'
    add(20000,'BR31_Shield_F2_Fast','bridge','',
        'Radiant Grief grants L19, +2 Fireflower exact at current league, 4 enabled support sockets; check STR/DEX/INT against the actual set.','Keep existing useful staff until stable wand+shield; check Fireflower self-hit. Fast branch gains instant rate at cost of damage per application.','Four-support version does not need a Perfect Jeweller; separate cost table covers optional five-slot preparation.')
    add(20000,'BR31_Shield_F4_Long','bridge','',
        'Radiant Grief L19, plain Fireflower +4, 4 supports with Eternal Flame II.','For a longer Ignite, compare full one-ignite and resist loss.','Historical +4 asks are not current.')
    add(50000,'BR31_H117_R5Greater_Int','bridge','Weapon_5_Greater',
        'Real 5-socket Runeseeker 100%; five Greater Desert; 114 INT minimum, 121 STR/25 DEX; +4 Fireflower; Warlord white-body architecture.','Ordinary runes and currently legal sockets first. Install 5th support only if actual gem space is unlocked.',mantle)
    add(100000,'BR31_R7Safe_A','bridge','Weapon_5_Greater',
        '5 Greater Desert in true 5 Runeseeker; +4 Fireflower; Vaal Tower Shield target +199 life/+277 armour/109% local armour/8% PDR/+3% max Fire and separately proven 30% block corruption; basic guards 87x3/75.','Five Greater before perfect. Re-test plain shield and gems only when alternative is in hand.','Ordinary published control still depends on exact actual shield. No shopping guarantee; desired stats, not universally minimal required.')
    add(200000,'D29__5G__F6W__2VNoPaleMegal','current','Weapon_5_Greater',
        'True 5-slot; witnessed +6 Fireflower with Chakra, preserved donor shell, both replaced jewels: 10% Fire, 10% Ignite, 8% regeneration rate, +1 max Fire control.','Compare against D29__5G__F4__2VNoPaleMegal. Exact 2-Voices already in D29, not evidence of cheap access.','Other donor gear/Legacy/2-Voices remain; not a shopping recommendation.')
    add(200000,'BR31_R29_Witness6G','bridge','',
        'One observed +300 Ward/six Greater body of weapon, do not count Ward for drained. Exact +6/Chakra and source-donor slots.','No need to acquire six before testing 200k; alternate route only if item already available.','The item is observed socketed: do not add material cost again to a finished ask.')
    add(300000,'True5_DeepFast_Ordinary4Chakra_Lesser','true5','Weapon_5_Lesser',
        'One true 5-slot +100% Runeseeker; ordinary +4/Chakra; no +6 requirement; rest of Deep unchanged.','Use this compare only if 5 Lesser already owned; 5 Greater was less expensive in the measured Chaos hour.','Other gear includes uncertain specialized items; not a cheap whole set.')
    add(300000,'V33_P_0V_Glove','late','',
        'Remove Voices, use natural uncorrupted jewels, observed 6 Greater + Ward, simple gloves, retaining +6 and specialised defensive architecture.',
        'Prioritise dry protection and recovery over 400k round-number. Do not source 2-Voices for this variant.',
        'Near-400k but gear proof and market HOLD. Defence metrics alone not full provenance.')
    add(400000,'True5_DeepFast_Ordinary4Chakra_Greater','true5','Weapon_5_Greater',
        'Exactly the same true-five shell, change only tiers: 5 greater; 3.7m and 90x3/75, 11,947 dry and 51.6k EHP.','Check protection before upgrading to Perfect; a small increase in paper DPS cannot replace failed defenses.','Excludes gear, supports, price of offhand and specialist jewels. Below 12K dry and 55K EHP.')
    add(400000,'V33_P_0V_Decay_Protect_life','late','',
        'No Voices. Moderate Katla-glove/Decay variant with legal rare affix count in model; verify actual item and Life repair.',
        'Compare first before searching for 2-Voices: close overloads and ensure exact real glove before buying.',
        'Other exact Cloak/Fireflower/jewels/belt and price remain HOLD.')
    add(400000,'V33_P_2V_Glove','late','',
        'Related protective architecture with 2 Voices. Use the exact validated two-slot version, not 4 inferred.',
        'Compare steady protection and price/provenance of the actual Voices. Not a mandatory rung.',
        'Late body/affixes/full cost HOLD.')
    add(500000,'True5_DeepFast_Original_Greater','true5','Weapon_5_Greater',
        'True 5 with 5 Greater; replace +4 with +6/Chakra; use actual item and verify Spirit.','Upgrade +5/+6 only after price and proper exact item evidence, prioritise EHP and lasting protection.','52k EHP despite 12k dry; do not call protected.')
    add(500000,'BR31_DeepFast_Witness6G','bridge','',
        'Observed six Greater/Ward whole weapon; rest of Deep price and exact construction held.','Alternative from 5 only if actual suitable six-slot weapon now exists.','Dry protects with the global gate in model; provenance and market HOLD.')
    add(750000,'MP_S_M7','master','',
        'Practical late architecture to compare; 3.7m/90x3+75/12.5k dry/60.9k EHP/+317 HP/s.','Do not buy maxed jewels or implicit/socket assumptions. Compare with v3.3 independent late-architecture evidence.','Numerical ≥750k only; legality/craft/market as a whole not confirmed in v3.2.')
    add(1000000,'Protected_1M_HOLD',None,'',
        'Requires ≥12k depleted PHYS, ≥55k EHP, ≥300 HP/s, ≥3.7m, at least 90/90/90/75.','Rerun search only with meaningful new source/interaction/patch.','No release-quality proof. Technical peak excluded.')
    rows_csv(out/'Milestone_Ladder.csv',rows)
if __name__=='__main__':
 p=argparse.ArgumentParser();[p.add_argument(n,type=Path) for n in ('v31','prior_arch','economy','out')];p.add_argument('--late',type=Path);a=p.parse_args();generate(a.v31,a.prior_arch,a.economy,a.out,a.late)
