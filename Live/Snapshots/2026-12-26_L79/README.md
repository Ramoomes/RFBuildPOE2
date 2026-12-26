# Kitava RF — L79 in-game snapshot (2026-12-26)

Status: SCREENSHOT_TRANSCRIPTION / POB_PENDING. Original six WebP screenshots were supplied in chat; the binary archive has not been uploaded to GitHub. The hashes below identify the original bytes. This is evidence of the current in-game character, not a new PoB export or a simulated build. Do not overwrite or treat Live/CurrentCharacter.xml as current until the fresh import is supplied.

## Character (observed)
- RFCH, Level 79 Smith of Kitava; Conquerors of Wraeclast; Shoreline Hideout.
- Strength 149, Dexterity 61, Intelligence 121.
- Life 2178, ES 143, Mana 710, Spirit 148.
- Life regeneration and total life recovery 239.6/s; damage taken recouped as life 17%.
- Mana recovery/regeneration 42/s; ES recharge 17.9/s, delay 3.23s; item ES 110.
- Armour 4720; estimated physical reduction 59% (not a fixed mitigation value); item armour 1353.
- Armour applying to fire 3209, cold 4625, lightning 3209; estimated hit reductions 21%, 27%, 21% respectively.
- Evasion 239, estimated 3%; item evasion 152; block 29%.
- Fire 77% (uncapped 218%), cold 75% (77%), lightning 75% (94%), chaos 75% (76%).
- 25% physical damage from hits taken as fire; elemental ailment threshold 1416.
- Flask life amount +30%; flask life recovery rate +40%; displayed flask charges gained per second 0.6 (not necessarily total local flask recovery).
- Charm charges used -15%; charm charges gained +30% (global panel values, not per-charm local modifiers).
- Movement speed +20%; enemy critical damage bonus -20%; maximum rage 30; inherent rage loss delay 4s, 5/s; maximum power/frenzy/endurance charges 3 each.

## Skills (observed)
Support gem capacity Str 12/29, Dex 4/12, Int 11/24. Raise Shield 18 (display DMG 4618); Burning Effigy 14; Spirit of Ngamahu 14; Radiance 18 (display DMG 5111); Candlemaker's Incinerate 16 (5947); Flameblast 16 (1711); Withering Presence 17; Overwhelming Presence 14; Blasphemy 14. Display DMG is not verified Ignite DPS. Individual support names cannot be reliably derived from icons; use new export.

## Equipment changes reported by player in chat
- Exceptional Ornate Plate: normal, quality 21%, item level 82, 600 base displayed armour before runes, 3 sockets, corrupted, regenerate 2.5% maximum life/s. Two Greater Iron Rune, one Greater Body Rune; previous calculated 816 armour, +75 life (verify in fresh import).
- Candlemaker: Greater Glacial Rune replaced with Soul Core of Puhuarte (+2% maximum fire resistance).
- Three charms: Thawing 435 Guard / 50% charges gained; Silver 456 / 59%; Staunching 429 / 55%. Quality not improved; do not assume corruption.
- Seething Ultimate Life Flask of the Sylvan: 460 life before quality/global modifiers, instant recovery, 50% reduced amount, 0.25 charges/s, 10 of 75 charges used. Purchased/recommended in chat; final quality to verify.
- Gloom Buckle, Ornate Belt: 2 slots, 15% reduced charm charges used, +167 life, +26% fire resistance, +20% chaos resistance, 30% increased Flask Charges gained, Flasks gain 0.58 charges/s, +291 Armour (desecrated). Discussed replacement, consistent with displayed global stats; exact equipped item to verify by fresh import.
- Fourth ascendancy planned Forged in Flame; confirm allocation, passive tree, supports and reservation in fresh export. No final optimization assumed.

## Original screenshot manifest (SHA-256)
| Filename | Bytes | SHA-256 |
|---|---:|---|
| 01_character_life_resistances.webp | 72652 | f88c3e38cc0f5c027ad8ad2c11e41a6f115ddebbfe54c1c2ee509c3376d97156 |
| 02_mana_armour_resistances.webp | 99596 | ceef8f955ac804ee5d6577590b5bc5d98bd51a308ebf1543a61cbfe53b726838 |
| 03_flasks_charms_misc.webp | 62336 | c936cb2377b92bb2b2fdbd440a8078cd912f07a3afa6ececb6dc1d0d0d8ef7b5 |
| 04_skills_top.webp | 111568 | b4d32c0b5d5bb9aa71ab90e63d51f4b32d828c0dd975861c019899eb6d2ac4f8 |
| 05_skills_middle.webp | 122002 | b96e9dd60a22483bd68a9385df649f7fb88c03e08f2d9163abbb3c3c491bb3e9 |
| 06_skills_bottom.webp | 100010 | f0feb035d70ce88087fdccc85bdce3f76f5f3442586f5f128d433e38f1f92e26 |

Archive prepared in chat: Kitava_RF_L79_2026-12-26_screenshots.zip (569134 bytes; SHA-256 10c5159babb41262d05885df7efbb6dc4a3bdad2a64cf78f3f27ace6ce772486). Not present in this repository as of this commit.

## Next step
When a fresh PoB export arrives, preserve the original, verify it reflects the level and new equipment, compare in-game stats with the snapshot, and only then update the current baseline. Cold uncapped resistance is 77%, chaos 76%; monitor these when raising maximum resistances or changing equipment.
