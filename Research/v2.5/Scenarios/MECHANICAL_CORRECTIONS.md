# v2.5 · corrections with separate game-data and native evidence
Versions: [GGG 1.0.0c Hotfix 5](https://pathofexile2.com/en/community/post/15409), [PoB Stable 0.27.0](https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2/releases/tag/v0.27.0) and independently downloaded Dev at **fe64d19f40608af7595d4a737441c7651aa33e2f**. Stable and Dev matching at this revision is replay agreement, not a client replication or two independent rulesets.

| Mechanical axis | Current reading and impact |
|---|---|
| Withered | [Official 1.0](https://pathofexile2.com/community/post/683/comment/1831): +5% increased **Damage over Time taken** per stack, up to ten, not Chaos-only. On three native repeated control builds (D018/E009/F013), Stacks 3 raise effective Ignite by exactly +15% whether Blackflame is equipped or not, neutral other taken modifiers. These are activated-label results, not guaranteed stack uptime. |
| Blackflame | [Current item data](https://poe2db.tw/us/Blackflame): adds curse/target-resistance tradeoff, ignition is taken as Chaos, and existing Wither on the target doesn't expire while your Ignite applies. Its separate Wither effect affects **Fire hits**, not Fire Ignite. Unlike Wither, the ring is optional for Fire Ignite and shortens duration. |
| Fire/Cold Exposure | [GGG 1.0](https://pathofexile2.com/community/post/683/comment/1569): Elemental resistance only. Native +30 Fire reduces pure-Fire Ignite by 30% from a zero-res control, but Chaos Ignite stays unchanged; +30 Chaos does the opposite. Cold resistance does not modify either Ignite. Frost Bomb can serve elemental skills/Infusion if its level gate is met; it does not put Chaos Exposure or an anti-recovery debuff on the target. |
| Exposure disagreement | The pinned generic PoB configuration flags are conditioned on CanApply and use a -20 placeholder; skill-specific effect and enemy-level cap can differ. Don't use the generic toggle as proof of actual exposure magnitude, activation, or availability. |
| Flammability | In this project this is the Ignite-application mechanism/ailment gate, not a replacement 1.0 active curse. Use the actual Elemental Weakness / Despair skill for resistance tests. |
| Light Radius | Repeated on A022, A033, D018, E053, F007, F013, E009 and E019: native +100/−100 Light changes the recorded Light stat but not Radiance active DPS or radius; equivalent additive Ignite magnitude and Area moves both as expected; one diagnostic correction vs duplicate injection verified in both inputs. This is an externally corrected model; the portable XML does not contain the diagnostic custom mods. |
| Withering Presence timing | Presence contact and application delay matter. Ten stacks are reasonable only when actual stacking and retention support it; without Blackflame's non-expiry clause a single slow source can reach fewer. Changes of aura shape and movement affect time in Presence. |
| E019 | Separate from neutral attainable shortlist. The ordinary amulet corruption pool includes +1 to all Skills, exactly +6 Fire rolls and the double-corruption currency exist individually, but no verified example of the full required +6/+1 + exact rolls + anoint was found. No invented success chance or price. |

[Native resistance controls](Blackflame_Resist_A_B.csv): 42 rows per engine, same metrics, no PoB source edits. Swapping out one unique changes base magnitude/duration independently of resistance; never infer the pure resistance effect by comparing two different rings. [Live protocol](../Method/Live_Protocol.md) if a controlled game test becomes available.

## Fire vs chaos against L83 Pinnacle
[60 native profiles](Elemental_Routes.csv), with 18 separately replayed in Dev. Fire replaces the Blackflame with a modest modeled Amethyst Ring (+13% implicit Chaos resistance, +45 Life). No conditional Fire Exposure added; separately modeled active Curse effects still require contact and action.

| D018 | Light active at zero Wither | At three achieved stacks |
|---|---:|---:|
| Chaos, no curse | 493 107 | 567 073 |
| Chaos, Blasphemy + Despair | 572 004 | 657 804 |
| Chaos, manually applied Despair | 690 349 | 793 902 |
| Fire, no curse | 204 335 | 234 986 |
| Fire, Blasphemy + Elemental Weakness | 290 156 | 333 679 |
| Fire, manually applied Elemental Weakness | 420 931 | 484 070 |

This is one high-level resist profile, not an across-enemies verdict. Wither Away conditional S01 gives D018 522 693 Light versus 493 107 neutral, physical threshold 11 588 → 10 424 without Ward. A faster possible first Wither is not a free permanent DPS upgrade. +60 Damage Gloam and +5 Maximum Fire rare belts are **upgraded** corruption paths, not ordinary Vaal: [Rings](https://poe2db.tw/us/Rings), [Belts](https://poe2db.tw/us/Belts). Full exact basket unconfirmed. Prospero's Coins require Assassin and are excluded for solo Smith ([game data](https://poe2db.tw/us/Prosperos_Coin)).

**Currency naming correction:** Kamasa's Orb of Sacrifice is for rare jewellery (including belts); Yaomac's is for weapon/quiver. Neither upgrades a unique Fireflower. Use the verified exchange source and the item-specific pool, not a generic corrupted-mod range.
