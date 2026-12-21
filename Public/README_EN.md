# Kitava RF v2.5 Public Edition

[v2.8 progression fixes: area-level affixes, Time of Need and four PoB/Planner checkpoints](v2.8/README_EN.md).

**The standalone XML/import code holds the exact stage level.** Switching Loadouts in the master does not change the global level; set it manually in that file.

**Path of Exile 2, Conquerors of Wraeclast · Warrior → Smith of Kitava.** Radiant Grief grants Radiance, an automated Ignite engine while you move near enemies. It is not PoE 1 Righteous Fire, a purchasable skill gem, or guaranteed instantaneous damage. Use a separate manual spell on tough single targets.

1. Pick your level in [Progression](Progression.md). Match the area/drop gates and quest books before copying the level template. Use the matching file in [Planner/](Planner/) or retrieve the native XML/import code in [PoB/](PoB/). The [clean Public PoB](Kitava_RF_v2.5_Public.xml) keeps the campaign route separate from six optional endgame examples. Set the character level from the Loadout name because it remains global in the master.
2. Put a selected `.build` in `Documents/My Games/Path of Exile 2/BuildPlanner` and choose it in the game. For **Radiance use the helmet tooltip**, and for **Solar Orb use the weapon tooltip**. The [official schema](https://www.pathofexile.com/developer/docs/game#buildplanner) defines its skill window around Uncut gems. Even a valid item-skill data ID does not prove that the client will show those recommendations in the cutting window. The inventory notes are included as a documented fallback; actual client display has not been confirmed.
3. See [skill/support requirements](Skills.csv) and [permanent quest rewards](Campaign_Bonuses.md). The character level, the Uncut Gem level, and a support gem’s numerical cutting tier are three different requirements. Time of Need is allowed at level 26, but requires an actual Uncut Spirit Gem L8. Do not assume it is already in your campaign inventory.

## Playing the build
- **Levels 1–15:** use a decent physical mace with Rolling Slam; trigger Boneshatter when foes are primed for Heavy Stun. Before you find the gems and sockets, one skill is enough. A clean early progression is more valuable than an expensive transitional weapon.
- **Level 16 and later:** Radiant Grief (level 16, 25 DEX) enables the switch. The Searing Touch (level 16, 31 INT) offers Flammability, Ignite Magnitude and spread; its Spell Fire modifier should not be assumed to scale Radiance. Stay on the starter if you lack the helmet or legal attributes. The exact level on a granted skill item is a cap; low-level characters do not cast its stated maximum.
- **Packs:** clip the edge of packs while moving. If no Ignite appears, re-enter safely; do not assume PoB's active DPS is an application rate. Longer duration and wider area are attractive for short passes. Faster damage delivery is valuable with sufficiently reliable reapplication; the real successful interval is not known.
- **Bosses:** start with Radiance and Ember Fusillade (stack, let them release, move). Add Solar Orb or Frost Bomb only if needed. Blackflame moves the enemy's taken Ignite damage to Chaos; manual Despair may help; Withered in 1.0 increases damage taken from all DoT, including pure Fire Ignite. Frost Bomb cannot supply Chaos Exposure. Test one well-supported Flameblast after reaching its gem/INT/Mana gate, rather than forcing five buttons. Do not add overlapping Ignites as independent damage; separate verified spell hits from pure Radiance.
- **Defence:** cap Fire/Cold/Lightning at 75% after the act penalty; then balance Life, Chaos resistance, Armour and recovery. Check Maximum Physical Hit with and without Ward and with mana/ES depleted. Wear normal body armour when an allocated Smith’s Masterwork branch requires it, not arbitrarily. When short on STR, lighten the base or use a belt/attribute node; when short on DEX, prioritize the helmet and green supports; reserve INT for the weapon and core spells. Keep optional gems underlevelled if upgrading would strip defensive gear or break Mana.
- **Support priority:** Ignite → Eternal Flame → Searing Flame when the tier is available → Magnified Area for wider clear → optional Fire Mastery only with the legal fifth socket and Uncut V. Ember Fusillade: Controlled Destruction → Fire Attunement for one fire hit, or Rapid Casting I instead if cast windows matter more → add Efficiency I only if Mana is the bottleneck; consider Elemental Focus only if you do not need Ember to inflict ailments. Reserve Jeweller spending for actual gains. For item skills, confirm the helmet's or staff's socket count and item-upgrade rules in the client before purchasing.
- **Spirit:** start with the free helmet skill. Use one 30-Spirit skill once you can pay it: Time of Need for periodic recovery, Withering Presence for Fire or Chaos DoT when the target stays in range long enough to ramp. At 50 Spirit choose Vitality I (20) OR Clarity I (10) on one 30-Spirit skill; allocating both needs 60; do not assume you already own every quest bonus. More budget is optional and belongs to the separate Spirit analysis. Herald of Ash depends on eligible martial weapon and kills with overkill; it is not a free generic Ignite multiplier.

## What to buy and when
| Role | Item or target | Replacement condition |
|---|---|---|
| Required enabler | Ordinary Radiant Grief | Keep for the entire route. Upgrade the cap only once it actually limits the effective skill level and the replacement is priced. |
| Long-term branch | Blackflame | Invest when duration and Chaos scaling/Despair work together. Stay on fire if that conversion harms the current route. |
| Cheap bridge | The Searing Touch | Keep through the campaign/early maps until an actually tested wand/defensive shield or Fireflower route wins. |
| Defensive bridge | Cloak of Flame, or a rare shield; Edyrn's Tusks situationally | Compare phys max, caps and shield options. The important Edyrn heavy-stun protection is conditional on sprinting. |
| Long-term rares | Movement/life/resistance boots, life/attribute gloves, rings and belt | Replace only when the whole loadout remains attribute-legal and capped. Seven-League Step's movement does not compensate for missing defences. |
| Endgame upgrades | Fireflower, legal rune bases or jewels | Compare actual fire gem level and self-hit, not the name alone; a more expensive roll or a technical Tabula/Voices package is not an automatic upgrade. |
| Situational | Ashcaller, Candlemaker | Buy only if the item is affordable and the tested change solves a real problem. |

Use low-tier appropriate runes to patch depleted resistances or defences. Respect the item level, socket capacity, compatible type and rune restrictions. Benchmark a shield against your current weapon before sacrificing its damage or spread. Rare names in the plan are mod targets, not shopping listings.

## Endgame files
`MapsStarter` offers a first-map progression; `BudgetEndgame` and `MidbudgetEndgame` are historical incremental-spend fixtures rather than price promises; `AdvancedBalanced` is wide D018; `HighDefense` is F013; `TechnicalOnly` is E009 for ceiling research, not a regular shopping list. Compare actual current listings, Gold, and unpriced rares instead of trusting Divine-tier labels. Do not expect mirror-tier optimizations at the ordinary route's cost.

**Do I need to use all the skills?** No. Move for clear; use one damage spell for a boss, and at most one situational action until testing justifies more.  
**Can I league-start SSF?** The starter does not require the unique, but the automatic switch does. This is a trade-league guide, not a guaranteed SSF route.  
**Does 1M DPS make it the best mapping build?** No. Active Ignite assumes a successful existing application, the external Light correction is a model, and neither validates client uptime. Width, duration, turn-back passes, defence and price matter.  
**Has this replaced the stable REC?** No. The Public Edition is separate; existing REC v1.3 files are untouched.

**Reshaping caution:** [official 1.0.0c notes](https://pathofexile2.com/news/12865) say reshaping a skill gem with additional sockets warns that it will be reduced to two sockets. Do not reshape your upgraded Ember merely to get an Uncut. Also read the actual cutting tier, not just the numeral in a support name.

[Additional 2–5 socket alternatives](Socket_Choices.md).

## What changed after the v2.5 mechanics audit
- **Pre-helmet Smithing Hammer:** use Fire Attunement and Rage I on Rolling Slam, Fire Attunement on Boneshatter. PoB selects the first damaging Slam rather than the movement-only roll. Brutality I/II grant 25/30% extra Physical and 50% less Elemental. Former rank III is **Pure Brutality**, a different mechanic: 30% more Physical and no Elemental or Chaos damage. Reassess Brutality I for a purely physical base, but don't put it on Radiance, Ember, or Solar Orb.
- **Ember:** Fire Attunement traded casting speed for stronger fire hits in the current route. At L25 average hit 89→108, casts/s 3.375→3.0, nominal direct DPS 300.375→324 (+7.86%) against the same target. Keep Rapid Casting when you have short cast windows; no sustained boss-rate claim. Controlled Destruction boosts spell hits and disables critical strikes. It isn't a generic Ignite multiplier.
- **Solar Orb:** replace wasted Efficiency I (native ManaCost was already zero) with Controlled Destruction. L25 nominal independent pulse DPS 58.47→71.43 with the same 2.9 m native radius. Never stack Solar and Radiance as two simultaneous independent Ignites.
- **Frost Bomb:** not an anti-recovery skill. Its element Exposure target cap is 20/29/39/43 at gem L1/4/7/8. Keep it only for the fire route in the covered enemy range. The plain Blackflame route drops it instead of requiring a wasted action. An enemy's Chaos resistance cannot be lowered by its Exposure. Client magnitude and PoB's generic exposure toggle may differ, so no permanent Exposure credit.
- **Ranks matter, but they are not synonyms.** Ignite I/II/III cut at I/III/V, raising Flammability and speed, not raw one-Ignite magnitude. Eternal I/II are +75/+100% duration at I/III; Inferno IV needs a real critical hit. Swift I/II share +30% ailment magnitude but reduce duration by 20/10%; Acute Affliction V is for short **non-ailment** DoT, not stronger Ignite. Scouring Flame is a Kalguuran Remnants craft with a Ward cost, not an Uncut support.

[Progression](Progression.md) · [socket alternatives](Socket_Choices.md) · [verification](Source/README.md)

**Economical D018 alternatives:** if the actual +6 Fireflower with Chakra can be sourced, the six-Greater alternative returned 459,679 modeled active DPS (93.22% of D018) at the same coverage and protection. Five Greater gave 415,102 (84.18%). These are tested alternatives, not the default D018 import or a confirmed full-basket price.

### Endgame research v2.6
Campaign, skill recommendations and Public Build Planner are unchanged. [New controlled endgame comparisons](../Research/v2.6/REPORT.md) cover optional defensive and high-investment builds, not mandatory trades. G000 preserves M000 active damage; G005 trades active damage for higher depleted physical tolerance.

### Jewel Progression v2.7
[When to allocate a socket and which affixes to keep](Jewel_Progression.md). Previous campaign versions are unchanged; see the v2.6 glove legality correction.

## v2.9 addendum
[Campaign, white armour, Incendiary and maps](v2.9/README_EN.md). Older profiles are kept unchanged.

## v3.0
[Charms, belts and early maps](v3.0/README_EN.md); existing REC is kept.

- [v3.1: generic H117, R7 and Protected Deep reference builds](v3.1/README_EN.md). No owner files or guaranteed market prices.
