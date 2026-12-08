# Gem TD v8.7: rebalance sheet

Patched map: `[BK's] Gem TD v8.7.w3x` (same folder). The original map is untouched. Every number below is what the patched map actually contains. To change a rule, edit the settings at the top of `rebalance.py` and rebuild.

## The rules

| Area | Before | After |
|---|---|---|
| Gold after each wave | 5 + 2 × wave | 10 + 4 × wave |
| Total income, waves 1–50 (bounty + wave bonus) | 13,690 | 33,670 |
| Upgrade prices | up to 12,000 per step | ×0.275 of the reference price list (Great gems 330, GOD Shadow 1030, Atomic 1240). The scale is the gold left for towers at wave 50 divided by 28,490, the gold the planned full board costs at reference prices, so the same board is affordable by wave 50 |
| Tower damage for gold-bought towers | free-form, up to 360k DPS | target effective DPS = 100 + 2.5 × total *reference* gold on its upgrade path (cheaper prices don't make towers weaker); ×0.6 for towers that give a damage aura. Towers reachable for ≤ 500 gold keep their damage unless they exceed 1.5× target |
| Critical strike | up to 66% chance, up to ×500 | max 30% chance, max ×5. Kill-scaled crits (Ancient Blood Stone) keep their progression, squeezed into ×2–×5 |
| Damage auras (per ability) | +20% to +600%, several per tower | capped by tower cost: +20% (cheap), +25% (< 2,000 gold path), +35% (< 4,000), +50% (top). One damage aura per tower, except the Aura tower line. Viper Slate's kill-scaled aura: +5% → +50% (was +20% → +200%) |
| Creep HP, waves 1–14 | — | unchanged |
| Creep HP, waves 15–50 | jumps up to 7× between waves, 1.1M at the end | derived from the board model below. Extreme: a full board needs 3.5 s of fire at wave 14 rising to 150 s at wave 50. Normal: 30% of that. Bosses ×2.5 (wave 15) → ×1.5 (wave 50). Up to wave 30 no creep has less HP than in the original. Wave 50: 378,400 HP Normal, 2,359,100 HP Extreme |
| Extreme air waves | same air creep as Normal | each air wave from 17 on has its own Extreme copy (added to the Extreme wave table), so the two modes are tuned separately |
| Creep armor, waves 31–50 | up to 350 (blocks 95.5%) | 3 at wave 30 rising to 30 at wave 50 (blocks ~63%), air included |
| Divine armor (waves 49–50) | takes 0.75× from everything | changed to fortified |
| Hidden HP on waves 48–50 | Phoenix +300k, wave 49–50 creeps +600k from item "life bonus" abilities (3–6 × 99,999) | removed; the HP column is the real HP. "Before" HP in the wave table includes the hidden bonus |
| Slates | flat damage; Elder spells only ×2 at 10 stars, Wraith flames fixed | Elder spells ×1.45 per star, Wraith flames ×1.3 per star (table below). No % max-HP burn |
| Boss COVID (damage test after the last wave) | 2.00 billion HP, after wave 50 | 328 million HP after wave 65 (3.2× the fire the whole last Extreme wave takes). Classic Mode uses the same boss, also after wave 65 (Classic Mode used to end at 42) |
| Classic Mode damage tests | GemBaby after wave 14: 5,250 HP, Mafababy after wave 28: 100,000 HP, divine | GemBaby: 40,200 HP, Mafababy: 834,900 HP (1× the fire the whole Extreme wave before it takes), fortified |
| Waves 51–65 | — | new: 51 Doom Guard, 52 Frost Wyrm, 53 Mountain Giant, 54 Crypt Lord, 55 Dread Lord, 56 Summon Azure Dragon, 57 Lich King, 58 Demon Hunter, 59 Fallen Paladin, 60 Chimaera, 61 Mountain King, 62 Blademaster, 63 Summon, 64 Green Dragon, 65 Arch Pit Lord. HP from the same board model, target fire time +6% per wave after 50, armor +1 per wave |
| Extreme late ramp | — | Extreme HP ×1 at wave 30 → ×1.3 at wave 50 and after, on top of ×1.875 |

## How the difficulty is set

Creep HP from wave 15 on comes from a model of what a player's towers can do, not from a hand-made curve.

* **Full board**: 90% of the gold left after Gem Quality and Extra Chances (next section) turned into upgraded towers at 9.1 DPS per gold actually paid, every damage-aura group (+150% on average by wave 50), −18 armor from shred towers, and the combined slates (Elder/Wraith star spells, holds, Viper aura) taking ~24% of each creep's HP. All of it ramps up as income comes in.
* **Setup bonus from Extra Chances**: picking the exact Perfect gems your recipes need makes a full setup more reliable, so the full board is assumed up to +15% stronger, growing with the chosen Perfect gems collected so far (0 before chancing starts, full at wave 50). Creep HP rises with it, so late waves are about 15% harder than without this.
* **Partial board** ("most but not all"): 65% of the gold, half the auras, a third of the armor shred, no combined slates, half the setup bonus.
* The table below shows, for each wave, **seconds of non-stop fire** each board needs to kill all 10 creeps.

| Wave 50 | Full board | Partial board |
|---|--:|--:|
| Extreme | **427.8 s** | 1919.5 s |
| Normal | 45 s | 229.2 s |

The intent: on Extreme only a full board keeps up, and a partial board needs about 4× longer. A partial board on Normal is about as hard as a full board on Extreme.

**How to tune after playtesting.** The model can't know how long creeps actually spend in range of your towers in a real maze. That's the one number to calibrate:
* If Extreme wave 50 is still beatable without a full board, raise `T_END`. If a full board can't beat it, lower it.
* If Normal is too hard or too easy, change `NORMAL_SHARE`.
* Boss strength comes from `boss_mult`.

## Gold sinks: Gem Quality and Extra Chances

The model assumes you buy these before towers, every game:

* **Increase Gem Quality** (8 levels, 20/50/80/110/140/170/200/230 gold = 1,000). Maxed, each gem is 30% Flawed / 30% Normal / 30% Flawless / 10% Perfect. Bought as soon as affordable: **maxed at wave 14**.
* **Increase Extra Chances** (5 levels, unlocked at max quality, ~500 gold assuming the stock +25 per level). Done by **wave 22**.
* **Extra Chance** (175 gold, once per round) **every round** from wave 14: 49 rounds, 8,575 gold.

From the script: with Extra Chance on, each of the 5 gems rolls 1 to (83 + research level), and anything above 80 is your chosen Perfect gem. That's **3/83 = 3.6% per gem** at research 0 and **8/88 = 9.1%** fully researched, so **38% per round** to get at least one. Over the game that's about **22 chosen Perfect gems**, landing in about 18 of the 49 rounds.

| Wave | Income so far | Gem Quality + Extra Chances so far | Left for towers |
|--:|--:|--:|--:|
| 10 | 640 | 570 (89%) | 70 |
| 15 | 1,380 | 1,300 (94%) | 80 |
| 20 | 2,020 | 1,925 (95%) | 95 |
| 25 | 3,380 | 3,075 (91%) | 305 |
| 30 | 4,660 | 3,950 (85%) | 710 |
| 35 | 5,790 | 4,825 (83%) | 965 |
| 40 | 7,890 | 5,700 (72%) | 2,190 |
| 45 | 10,800 | 6,575 (61%) | 4,225 |
| 50 | 15,290 | 7,450 (49%) | 7,840 |

Income stays low (10 + 4 × wave after each wave), so after paying for all of this only about 7,840 gold goes into towers by wave 50. Upgrade prices are scaled down to match, which keeps the board affordable, but mostly in the last 10–15 waves: high-level towers come late. Until about wave 30, Extra Chance takes most of each round's gold. Creep HP up to wave 30 never drops below the original anyway.

Strongest single towers now: Aura Max 10,635 DPS, Ultimate MAX 10,380 DPS, Infinity Stone 10,038 DPS. Value per gold is flat across tiers: about 9,085 effective DPS per 1,000 gold for damage towers and about 5,451 for aura towers, so a wide board of many high-level towers beats saving for one.

## Towers

Only towers with a change are listed. Basic gems and free recipe towers are unchanged. *Path* = total upgrade gold to reach the tower. *DPS* = average damage ÷ cooldown × expected crit, single target, before armor.

### T3 Special

| Tower | Upgrade price | Path | Avg damage | CD | Crit | DPS | Damage aura | DPS per 1k gold |
|---|--:|--:|--:|--:|---|--:|---|--:|
| Lucky China Jade | 250 | 295 | 90 | 0.35 | 5%x8 → **5%x5** | 347 → **309** | — | 1,046 |
| Ancient Blood Stone | 200 | 300 | 900 → **371** | 0.8 | 10%x10 → **10%x2** | 2,137 → **510** | +40% → **+20%** | 1,700 |
| Enchanted Emerald | 225 | 325 | 375 | 0.7 | 10%x10 + 25%x8 → **10%x5 + 25%x5** | 1,862 → **1,232** | — | 3,791 |
| Mystic Black Opal | 275 | 375 | 170 | 1.0 | — | 170 | +40% → **+25%** | 453 |
| Great Pink Diamond | 300 | 400 | 2,000 → **443** | 0.65 | 15%x20 → **15%x5.1** | 11,846 → **1,101** | — | 2,752 |
| Egyptian Gold | 400 | 500 | 500 | 0.75 | 30%x2 → **30%x2.5** | 867 → **967** | — | 1,933 |
| Ultimate Sapphire I | 3,000 → **415** | 3,280 → **695** | 600 → **720** | 0.8 | 50%x25 → **30%x5** | 9,750 → **1,980** | +100% → **+25%** | 2,849 |
| BIG Opal | 1,000 → **330** | 1,375 → **705** | 300 → **781** | 0.6 | 10%x20 → **10%x5** | 1,450 → **1,822** | +100% → **+30%** | 2,585 |
| Dimas Barbosa | 1,000 → **330** | 1,375 → **705** | 700 → **690** | 0.5 | 40%x10 → **30%x5** | 6,440 → **3,036** | — | 4,306 |
| Egyptian Diamond | 2,000 → **495** | 2,500 → **995** | 500 → **1,313** | 0.75 | 50%x25 + 30%x2 → **32%x5 + 30%x2** | 8,767 → **4,349** | — | 4,371 |
| Ultimate Sapphire II | 3,000 → **415** | 6,280 → **1,110** | 600 → **1,151** | 0.8 | 50%x50 → **33%x5.3** | 19,125 → **3,480** | +200% → **+35%** | 3,135 |
| Ultimate Sapphire III | 3,000 → **415** | 9,280 → **1,525** | 700 → **1,547** | 0.8 | 50%x120 → **35%x5.5** | 52,937 → **4,979** | +300% → **+40%** | 3,265 |
| Atomic | 12,000 → **1,240** | 12,290 → **1,530** | 666 → **783** | 0.2 | 50%x500 → **30%x5** | 834,165 → **8,613** | — | 5,629 |
| Ultimate Sapphire IV | 6,000 → **495** | 15,280 → **2,020** | 700 → **2,042** | 0.8 | 50%x200 → **36%x5.6** | 87,937 → **6,779** | +400% → **+50%** | 3,356 |
| Serendibite | 8,000 → **1,030** | 10,500 → **2,025** | 7,000 → **5,016** | 1.5 | 44%x55 → **35%x5.5** | 115,547 → **8,611** | +200% + +100% + +100% → **+50%** | 4,252 |
| Ultimate Sapphire V | 6,000 → **495** | 21,280 → **2,515** | 800 → **2,431** | 0.8 | 60%x350 → **38%x5.8** | 210,400 → **8,581** | +500% → **+55%** | 3,412 |
| Ultimate MAX | 6,000 → **495** | 27,280 → **3,010** | 8,000 → **2,768** | 0.8 | 60%x60 → **40%x6** | 364,000 → **10,380** | +600% → **+60%** | 3,449 |

### T4 Great

| Tower | Upgrade price | Path | Avg damage | CD | Crit | DPS | Damage aura | DPS per 1k gold |
|---|--:|--:|--:|--:|---|--:|---|--:|
| Great Topaz | 1,000 → **330** | 1,000 → **330** | 300 → **900** | 0.6 | 10%x10 → **10%x5** | 950 → **2,100** | — | 6,364 |
| Great Ruby | 1,000 → **330** | 1,000 → **330** | 300 → **540** | 0.6 | 10%x10 → **10%x5** | 950 → **1,260** | +20% | 3,818 |
| Great Sapphire | 1,000 → **330** | 1,000 → **330** | 500 → **1,500** | 1.0 | 10%x10 → **10%x5** | 950 → **2,100** | — | 6,364 |
| Great Diamond | 1,000 → **330** | 1,000 → **330** | 700 → **1,050** | 1.0 | 25%x5 | 1,400 → **2,100** | — | 6,364 |
| Great Emerald | 1,000 → **330** | 1,000 → **330** | 500 → **1,500** | 1.0 | 10%x10 → **10%x5** | 950 → **2,100** | — | 6,364 |
| Great Amethyst | 1,000 → **330** | 1,250 → **580** | 800 → **2,725** | 1.0 | — | 800 → **2,725** | — | 4,698 |
| Great Opal | 1,000 → **330** | 1,305 → **635** | 600 → **2,863** | 1.0 | — | 600 → **2,863** | — | 4,509 |
| Great Aquamarine | 1,000 → **330** | 1,305 → **635** | 500 → **491** | 0.4 | 10%x10 → **10%x5** | 2,375 → **1,718** | +30% → **+25%** | 2,706 |

### T5 Yellow (top)

| Tower | Upgrade price | Path | Avg damage | CD | Crit | DPS | Damage aura | DPS per 1k gold |
|---|--:|--:|--:|--:|---|--:|---|--:|
| Stone of Life | 1,000 → **330** | 1,295 → **625** | 900 → **1,998** | 1.0 | 10%x10 → **10%x5.2** | 1,710 → **2,837** | — | 4,539 |
| Extreme | 2,000 → **495** | 2,400 → **895** | 1,000 → **161** | 0.1 | 30%x6 + 10%x10 → **30%x5.2 + 10%x5** | 32,500 → **4,089** | — | 4,569 |
| Professional King | 4,000 → **660** | 4,400 → **990** | 3,000 → **320** | 0.22 | 15%x15 + 10%x10 → **18%x5.3 + 10%x5** | 52,705 → **3,057** | +100% → **+50%** | 3,088 |
| Galaxy | 7,000 → **990** | 7,325 → **1,315** | 7,000 → **2,682** | 1.5 | 44%x44 → **30%x5.4** | 92,960 → **4,148** | +200% → **+50%** | 3,154 |
| Aura | 5,000 → **825** | 6,250 → **1,405** | 1 | 1.0 | — | 0 | +100% + +100% → **+35% + +35%** | — |
| Legend | 4,000 → **660** | 6,400 → **1,555** | 6,000 → **2,934** | 1.5 | 50%x60 → **33%x5.5** | 122,000 → **4,861** | +100% → **+50%** | 3,126 |
| Aura level 2 | 5,000 → **825** | 11,250 → **2,230** | 3 | 0.9 | — | 0 | +300% + +300% → **+50% + +50%** | — |
| Universe | 7,000 → **990** | 14,325 → **2,305** | 8,000 → **5,063** | 1.5 | 10%x100 → **33%x5.7** | 58,133 → **8,610** | +200% → **+55%** | 3,736 |
| Secret gem | 8,000 → **1,030** | 14,400 → **2,585** | 7,000 → **9,468** | 3.0 | 35%x350 → **36%x5.8** | 287,350 → **8,610** | +100% → **+55%** | 3,331 |
| Aura Max | 5,000 → **825** | 16,250 → **3,055** | 5,000 → **4,834** | 1.0 | 50%x55 → **30%x5** | 140,000 → **10,635** | +300% + +300% → **+55% + +50%** | 3,481 |

### T6 Red (god)

| Tower | Upgrade price | Path | Avg damage | CD | Crit | DPS | Damage aura | DPS per 1k gold |
|---|--:|--:|--:|--:|---|--:|---|--:|
| Helltaker | 1,000 → **330** | 1,295 → **625** | 1,000 |  | 5%x8 → **8%x5.2** | 0 | +100% → **+25%** | — |
| Bloody Sovereign's Orb | 5,000 → **1,030** | 5,300 → **1,330** | 2,000 → **3,131** | 0.8 | 50%x50 → **30%x5** | 63,750 → **8,610** | +200% → **+50%** | 6,474 |
| Master Opal | 8,000 → **1,030** | 9,375 → **1,735** | 7,000 → **3,557** | 1.5 | 60%x68 → **30%x5.5** | 192,267 → **5,573** | +200% → **+50%** | 3,212 |
| Infinity Stone | 10,000 → **1,155** | 11,375 → **1,860** | 7,000 → **6,059** | 1.5 | 60%x90 → **33%x5.5** | 253,867 → **10,038** | — | 5,397 |
| GOD Shadow | 6,000 → **1,030** | 10,400 → **2,020** | 7,000 → **5,426** | 1.5 | 66%x77 → **30%x5.6** | 238,747 → **8,609** | +200% → **+55%** | 4,262 |
| Hero Opal | 8,000 → **1,030** | 17,375 → **2,765** | 8,000 → **5,343** | 1.5 | 66%x88 → **33%x5.9** | 311,573 → **9,322** | +400% → **+55%** | 3,371 |

### Slate

| Tower | Upgrade price | Path | Avg damage | CD | Crit | DPS | Damage aura | DPS per 1k gold |
|---|--:|--:|--:|--:|---|--:|---|--:|
| Viper Slate | 0 | 0 | 120 | 0.5 | — | 0 | +20% → **+5%** | — |

## Slates

No % max-HP burn (v8.4 had one). Basic slates work as in v7.9. Combined slates scale with their **stars** (1 star per 10 kills, 10 stars max): Elder Slate spell damage and Wraith Slate flames grow per star, Viper Slate's damage aura grows with kills, Ancient Slate holds and shreds armor as before.

| Stars | Fan of Knives | Thunder Clap | Poison Shot | Frost Nova | Shockwave | Forked Lightning | Wraith flames per stack | Wraith explosion |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 0 | 300 | 300 | 100 | 300 | 200 | 400 | 350 | 500 |
| 2 | 631 | 631 | 210 | 631 | 420 | 841 | 592 | 845 |
| 4 | 1,326 | 1,326 | 442 | 1,326 | 884 | 1,768 | 1,000 | 1,428 |
| 7 | 4,043 | 4,043 | 1,348 | 4,043 | 2,695 | 5,391 | 2,196 | 3,137 |
| 10 | 12,325 | 12,325 | 4,108 | 12,325 | 8,217 | 16,434 | 4,825 | 6,893 |

## Waves

*HP* is the Normal creep; *Extreme HP* is the creep Extreme mode spawns instead (from wave 17). Armor is before the difficulty aura (Normal −2, Hard +8, Extreme +12). *Secs* = seconds of non-stop fire the modelled board needs for the whole wave (see above). It shows the shape of the difficulty, not a promise.

| Wave | Creep | Kind | HP (Normal) | Extreme HP | Armor | Armor type | Extreme: full / partial secs | Normal: full / partial secs | Gold after wave | Total gold so far |
|--:|---|---|--:|--:|--:|---|--:|--:|--:|--:|
| 1 | Summon Egg (h00D) | ground | 10 | — | 0 | normal | 3 / 4 | 1.6 / 2.1 | 17 → **24** | 17 → **24** |
| 2 | Mini Gecko (h00Z) | ground | 25 | — | 0 | medium | 4.6 / 5.8 | 2.4 / 3 | 19 → **28** | 36 → **52** |
| 3 | Cute Chicken (h010) | ground | 50 | — | 0 | heavy | 3.7 / 5.1 | 1.9 / 2.6 | 21 → **32** | 57 → **84** |
| 4 | Bat (h011) | air | 100 | — | 0 | none | 10.9 / 13.4 | 5.7 / 7 | 33 → **46** | 90 → **130** |
| 5 | Rockmen (h012) | ground | 100 | — | 0 | fort | 4.3 / 5.7 | 2.2 / 3 | 35 → **50** | 125 → **180** |
| 6 | Bigger Rockmen (h013) | ground | 150 | — | 0 | fort | 8.2 / 10.1 | 4.3 / 5.2 | 37 → **54** | 162 → **234** |
| 7 | Summon (h01C) | boss | 444 | — | 0 | none | 13.3 / 17.6 | 6.9 / 9.2 | 219 → **238** | 381 → **472** |
| 8 | Flying Machine (h01D) | air | 260 | — | 0 | none | 9.3 / 11.9 | 4.8 / 6.2 | 61 → **82** | 442 → **554** |
| 9 | Hoodsmen (h01E) | ground | 230 | — | 0 | heavy | 4.1 / 5.6 | 2.1 / 2.9 | 53 → **76** | 495 → **630** |
| 10 | Merc (h01F) | ground | 450 | — | 1 | hero | 13.2 / 16 | 7 / 8.5 | 55 → **80** | 550 → **710** |
| 11 | Giant Slug (h01G) | ground | 530 | — | 1 | fort | 9.4 / 12.4 | 4.9 / 6.6 | 57 → **84** | 607 → **794** |
| 12 | Green Dragon (h01H) | air | 600 | — | 1 | none | 22.4 / 24.6 | 11.8 / 13 | 79 → **108** | 686 → **902** |
| 13 | Long spider (h01I) | ground | 750 | — | 1 | normal | 12.3 / 15.7 | 6.5 / 8.3 | 71 → **102** | 757 → **1,004** |
| 14 | Summon (h01J) | boss | 4,567 | — | 1 | medium | 136.6 / 141.6 | 72.3 / 75.1 | 333 → **366** | 1,090 → **1,370** |
| 15 | Demon (h01K) | ground | 1,050 | — | 1 | small | 19.9 / 23.1 | 10.5 / 12.2 | 75 → **110** | 1,165 → **1,480** |
| 16 | Bird (h01L) | air | 1,300 | — | 1 | none | 37.3 / 38.6 | 19.7 / 20.4 | 97 → **134** | 1,262 → **1,614** |
| 17 | Raider (h01M) | ground | 1,050 | 1,350 → **4,940** | 1 | small | 63.2 / 77.7 | 7.1 / 8.7 | 89 → **128** | 1,351 → **1,742** |
| 18 | Razormane (h01P) | ground | 1,200 | 1,440 → **5,260** | 1 | none | 114.2 / 115 | 13.8 / 13.9 | 91 → **132** | 1,442 → **1,874** |
| 19 | Water (h01Q) | ground | 1,500 | 2,040 → **7,460** | 1 | hero | 89.6 / 106.8 | 9.5 / 11.4 | 93 → **136** | 1,535 → **2,010** |
| 20 | Tamed Bird (h01R) | air | 4,200 | 4,200 → **10,600** | 1 | none | 160.1 / 182.3 | 33.5 / 38.2 | 115 → **160** | 1,650 → **2,170** |
| 21 | Summon (h01S) | boss | 23,456 | 23,456 → **66,000** | 2 | heavy | 862.3 / 962.2 | 165.7 / 185.6 | 647 → **694** | 2,297 → **2,864** |
| 22 | Mine Cart (h01T) | ground | 1,950 | 2,700 → **9,870** | 2 | fort | 67.4 / 89.8 | 7.1 / 9.6 | 109 → **158** | 2,406 → **3,022** |
| 23 | Dead Miner (h01U) | ground | 2,250 | 3,300 → **12,100** | 2 | small | 81.9 / 107.6 | 8.1 / 10.8 | 111 → **162** | 2,517 → **3,184** |
| 24 | Ghost Bird (h01X) | air | 8,800 | 8,800 → **24,800** | 1 | none | 187.7 / 243.5 | 34.9 / 45.7 | 133 → **186** | 2,650 → **3,370** |
| 25 | Mine Disease (h01Y) | ground | 3,000 | 4,050 → **14,800** | 2 | small | 92.6 / 120.1 | 10 / 13.2 | 125 → **180** | 2,775 → **3,550** |
| 26 | Wild Pig (h01Z) | ground | 3,750 | 5,250 → **19,200** | 2 | fort | 114.2 / 147.9 | 11.9 / 15.6 | 127 → **184** | 2,902 → **3,734** |
| 27 | Kitty (h020) | ground | 3,750 | 6,000 → **21,900** | 2 | hero | 123.1 / 159.6 | 11.2 / 14.8 | 129 → **188** | 3,031 → **3,922** |
| 28 | Summon Air (h021) | boss | 22,000 | 22,000 → **61,900** | 10 | none | 488 / 631.7 | 109.4 / 142.9 | 461 → **522** | 3,492 → **4,444** |
| 29 | Turtle (h022) | ground | 5,250 | 7,500 → **27,400** | 2 | heavy | 87.3 / 131.6 | 8.8 / 13.6 | 143 → **206** | 3,635 → **4,650** |
| 30 | Orge Lord (h023) | ground | 5,250 | 9,000 → **32,900** | 3 | fort | 101.7 / 154.2 | 8.7 / 13.6 | 145 → **210** | 3,780 → **4,860** |
| 31 | Blue Panda (h024) | ground | 6,000 → **3,780** | 9,720 → **17,100** | 3 → **4** | medium | 51.1 / 78 | 6.2 / 9.8 | 147 → **214** | 3,927 → **5,074** |
| 32 | Black Dragon (h025) | air | 38,000 → **3,430** | 38,000 → **32,000** | 2 → **6** | none | 111.8 / 172 | 6.9 / 10.9 | 169 → **238** | 4,096 → **5,312** |
| 33 | Warlock Orc (h026) | ground | 7,500 → **4,660** | 11,250 → **23,200** | 3 → **7** | small | 64.9 / 101.5 | 7.6 / 12.3 | 161 → **232** | 4,257 → **5,544** |
| 34 | Succubus (h028) | ground | 7,800 → **5,350** | 12,750 → **27,400** | 3 → **8** | normal | 72.8 / 115.4 | 8.5 / 13.8 | 163 → **236** | 4,420 → **5,780** |
| 35 | Summon (h02A) | boss | 234,567 → **11,400** | 234,567 → **61,100** | 40 → **10** | hero | 158.4 / 254.5 | 18.2 / 30.1 | 975 → **1,050** | 5,395 → **6,830** |
| 36 | Red Dragon (h02B) | air | 66,000 → **10,900** | 66,000 → **45,000** | 2 → **11** | none | 71.3 / 143.8 | 10.4 / 22.2 | 187 → **264** | 5,582 → **7,094** |
| 37 | Tauren (h02C) | ground | 10,500 → **14,700** | 16,500 → **81,100** | 3 → **12** | normal | 104.2 / 213.6 | 11.6 / 25.1 | 179 → **258** | 5,761 → **7,352** |
| 38 | Tauren Chief (h02D) | ground | 12,000 → **16,100** | 18,000 → **92,500** | 3 → **14** | small | 117.1 / 242.8 | 12.9 / 28.1 | 181 → **262** | 5,942 → **7,614** |
| 39 | Prisoner (h02E) | ground | 13,500 → **18,400** | 18,000 → **108,700** | 3 → **15** | heavy | 131.7 / 277.3 | 14.3 / 31.5 | 183 → **266** | 6,125 → **7,880** |
| 40 | Spirit Bird (h02F) | air | 150,000 → **17,300** | 150,000 → **81,500** | 2 → **17** | none | 114 / 243.1 | 15.9 / 35.4 | 205 → **290** | 6,330 → **8,170** |
| 41 | Kon (h02G) | ground | 30,000 → **23,700** | 30,000 → **138,300** | 7 → **18** | fort | 166.5 / 360.4 | 17.6 / 40.1 | 287 → **374** | 6,617 → **8,544** |
| 42 | Summon (h02H) | boss | 456,789 → **49,900** | 456,789 → **318,400** | 100 → **19** | small | 323.5 / 731.1 | 33.8 / 80 | 1,289 → **1,378** | 7,906 → **9,922** |
| 43 | NecroGem (h04C) | ground | 60,000 → **55,700** | 40,000 → **406,000** | 15 → **21** | normal | 210.4 / 606.1 | 21.7 / 65.7 | 391 → **482** | 8,297 → **10,404** |
| 44 | Wisp (h04I) | air | 420,000 → **59,000** | 420,000 → **295,600** | 20 → **22** | none | 181.9 / 540.6 | 24.1 / 76.9 | 293 → **386** | 8,590 → **10,790** |
| 45 | Scorpion (h04D) | ground | 90,000 → **82,600** | 60,000 → **622,000** | 15 → **23** | small | 265.8 / 832.5 | 26.7 / 88.2 | 495 → **590** | 9,085 → **11,380** |
| 46 | MaulMorl (h04E) | ground | 120,000 → **103,200** | 120,000 → **701,200** | 15 → **25** | medium | 298.7 / 975.7 | 29.7 / 104.5 | 597 → **694** | 9,682 → **12,074** |
| 47 | PitBoss (h04F) | ground | 200,000 → **138,000** | 200,000 → **947,400** | 15 → **26** | heavy | 335.5 / 1189.3 | 32.9 / 126.7 | 699 → **798** | 10,381 → **12,872** |
| 48 | Phoenix (h04J) | air | 799,997 → **156,400** | 799,997 → **636,000** | 50 → **27** | none | 221.8 / 836.9 | 36.5 / 151.3 | 601 → **702** | 10,982 → **13,574** |
| 49 | Summon (h04G) | boss | 1,099,994 → **345,900** | 1,099,994 → **2,196,500** | 150 → **29** | divine → **fort** | 582.3 / 2288.7 | 62 / 267.9 | 1,603 → **1,706** | 12,585 → **15,280** |
| 50 | MadMiner (h04H) | ground | 1,099,994 → **378,400** | 1,099,994 → **2,359,100** | 350 → **30** | divine → **fort** | 427.8 / 1919.5 | 45 / 229.2 | 1,105 → **1,210** | 13,690 → **16,490** |
| 51 | Doom Guard (h0B0) [new] | ground | — → **434,500** | — | — → **31** |  → **fort** | 453.4 / 1932.8 | 47.7 / 228.7 | — → **824** | — → **17,314** |
| 52 | Frost Wyrm (h0B2) [new] | air | — → **405,400** | — | — → **32** |  → **none** | 251.4 / 1036.6 | 50.6 / 232.7 | — → **828** | — → **18,142** |
| 53 | Mountain Giant (h0B4) [new] | ground | — → **522,200** | — | — → **33** |  → **fort** | 509.5 / 2032.8 | 53.6 / 237 | — → **882** | — → **19,024** |
| 54 | Crypt Lord (h0B6) [new] | ground | — → **572,800** | — | — → **34** |  → **fort** | 540.1 / 2082.4 | 56.8 / 241.1 | — → **886** | — → **19,910** |
| 55 | Dread Lord (h0B8) [new] | ground | — → **626,900** | — | — → **35** |  → **fort** | 572.5 / 2134.6 | 60.2 / 245.6 | — → **940** | — → **20,850** |
| 56 | Summon Azure Dragon (h0BA) [new] | boss | — → **876,000** | — | — → **36** |  → **none** | 297.6 / 1085.6 | 95.7 / 380 | — → **1,744** | — → **22,594** |
| 57 | Lich King (h0BC) [new] | ground | — → **792,400** | — | — → **37** |  → **fort** | 643.2 / 2350.6 | 67.7 / 268 | — → **998** | — → **23,592** |
| 58 | Demon Hunter (h0BE) [new] | ground | — → **865,200** | — | — → **38** |  → **fort** | 681.8 / 2488.7 | 71.7 / 282.8 | — → **1,002** | — → **24,594** |
| 59 | Fallen Paladin (h0BG) [new] | ground | — → **943,000** | — | — → **39** |  → **fort** | 722.7 / 2635 | 76 / 298.4 | — → **1,056** | — → **25,650** |
| 60 | Chimaera (h0BI) [new] | air | — → **874,700** | — | — → **40** |  → **none** | 300.5 / 1094.7 | 80.6 / 315.1 | — → **1,060** | — → **26,710** |
| 61 | Mountain King (h0BK) [new] | ground | — → **1,121,100** | — | — → **41** |  → **fort** | 812.1 / 2954.7 | 85.4 / 332.7 | — → **1,114** | — → **27,824** |
| 62 | Blademaster (h0BM) [new] | ground | — → **1,222,600** | — | — → **42** |  → **fort** | 860.8 / 3129.4 | 90.5 / 351.4 | — → **1,118** | — → **28,942** |
| 63 | Summon (h0BO) [new] | boss | — → **1,996,900** | — | — → **43** |  → **fort** | 1368.6 / 4971.5 | 144 / 556.8 | — → **2,272** | — → **31,214** |
| 64 | Green Dragon (h0BQ) [new] | air | — → **1,294,400** | — | — → **44** |  → **none** | 316.2 / 1150.2 | 101.7 / 393.1 | — → **1,176** | — → **32,390** |
| 65 | Arch Pit Lord (h0BS) [new] | ground | — → **1,653,500** | — | — → **45** |  → **fort** | 1025.2 / 3726.1 | 107.8 / 415.4 | — → **1,280** | — → **33,670** |

## Not changed

* Basic gems (Chipped → Perfect) and free recipe towers. Their damage is unchanged, but auras and armor reduction still help them late.
* Trigger-based on-hit effects (gold procs, lightning, frost nova, stuns, the Damage/Hold/Ancient slate script damage). Slates get the new % damage on top.
* Creep bounty, lives lost per leak, speed, waves 1–30, the post-wave-50 damage test, the slot machine and blackjack.
* Tooltips: crit, aura and damage numbers in the changed towers' and abilities' text were rewritten to the new values, and changed towers get a blue *[Rebalanced]* line with their new average damage and DPS. The rest of the text is original.

## Playtest checklist

1. The map loads and wave 1 starts (this confirms the script edit compiles).
2. Place a slate, watch a creep's HP drop about once per second while it's in range.
3. Wave bonus: the gold after wave 1 should be 14 (10 + 4).
4. Check a Great gem upgrade costs 800 and GOD Shadow 2,200.
5. On Extreme, wave 20 should spawn "Extreme Tamed Bird" (the new Extreme air creeps).
6. Play Extreme to wave 50 with a full board, then without one. Tune `T_END` (Extreme) and `NORMAL_SHARE` (Normal) in `rebalance.py` and rebuild.
