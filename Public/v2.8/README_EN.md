# Kitava RF v2.8 public progression corrections
These checkpoints supplement the existing guide. REC v1.3 and the previous imports are unchanged.

| Checkpoint | PoB import code | Build Planner |
|---|---|---|
| Level 16, rare affixes available to area level 15 | [Code](PoB/L016_AreaAffixes_v28.pob.txt) | [Planner](Planner/L016_AreaAffixes_v28.build) |
| Act III example L35: Time of Need, 30 Spirit | [Code](PoB/Act3_TimeOfNeed_L35.pob.txt) | [Planner](Planner/Act3_TimeOfNeed_L35.build) |
| Act III example L40: Time of Need and Withering Presence, 60 Spirit | [Code](PoB/Act3_TimeOfNeed_Withering_L40.pob.txt) | [Planner](Planner/Act3_TimeOfNeed_Withering_L40.build) |
| Level 65, rare affixes available to area level 61 | [Code](PoB/L065_AreaAffixes_v28.pob.txt) | [Planner](Planner/L065_AreaAffixes_v28.build) |

- Time of Need L8: Uncut Spirit Gem L8+, character L26, 38 Str/17 Int; L10: Uncut Spirit Gem L10+, character L36, 51 Str/22 Int. Both reserve 30 Spirit. Cooldown Recovery I/II use Uncut Support III/IV respectively and shorten the blessing interval. PoB estimates about 117 Life per 7.16 s for the L35 checkpoint and 166 per 7.03 s for L40 using CDR I; these are not in-client measurements.
- If unclaimed, Ignagduk in Azak Bog also grants a permanent +30 Spirit and a L10 Uncut Spirit Gem. Withering Presence ramps with time and is not a guaranteed map-clearing multiplier.
- L16 lower rare affixes preserve damage and EHP but lose movement speed. L65 loses about 0.63% active damage and 1.36% EHP. These restrictions apply to the rare affix item level, and do not imply guaranteed found uniques or gems.
- Radiance is a non-hit source. Displayed PoB hit chance is not its application probability; compare the 50% Flammability threshold, contact time, full Ignite and damage radius separately. [Method](../../Research/v2.8/Model_RU.md)
- Some historical research gear is illegal or unresolved. Do not build shopping lists from the benchmark XML. [Audit](../../Research/v2.8/Legality/LEGALITY.md)

[Gear](Gear.csv) · [Spirit budget](Spirit.csv) · [Gems and requirements](../Skills.csv).
