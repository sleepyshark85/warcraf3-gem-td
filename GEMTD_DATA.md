# [BK's] Gem TD: v7.9 vs v8.7

Every number is read from the two map files, `[BK's] Gem TD v7.9.w3x` and `[BK's] Gem TD v8.7.w3x`. A cell shows one value when both versions agree, and `v7.9 → **v8.7**` when they differ. Spreadsheet versions: `GEMTD_TOWERS.csv`, `GEMTD_WAVES.csv`. Why each change was made: `REBALANCE.md`.

## How to read the numbers

* **Upgrade price**: gold to upgrade *into* this tower. Base gems and recipe combines are free.
* **Path**: cheapest total upgrade gold to reach the tower from free gems.
* **DPS**: average damage ÷ cooldown × expected crit, single target, before armor. Damage auras, trigger effects, splash and armor reduction aren't included.
* **Aura**: damage aura the tower gives nearby towers. Auras of the same group don't stack (see `REBALANCE.md` → stacking).
* **HP** includes hidden HP from item "life bonus" abilities (v7.9 waves 48–50 had +300k to +600k this way).
* **Eff. HP** = HP a pierce tower must actually deal through armor and the armor-type table, per creep, on Normal (armor −2).
* Ranges and dice that the map leaves at the unit type's default are approximate.
* Slates with a 0.05 s cooldown (Poison, Ancient, Hold, Damage) attack as fast as their animation allows, so their DPS figure is a theoretical maximum. Their real job is the on-hit effect (poison, hold, script damage).

## Economy and global rules

| | v7.9 | v8.7 |
|---|--:|--:|
| Gold after each wave | 5 + 2 × wave | 10 + 4 × wave |
| Number of waves | 50 | 65 |
| Total income, waves 1–50 (incl. 10 starting gold) | 13,700 | 16,500 |
| Total income, all waves | 13,700 | 33,680 |
| Gem Quality (8 levels) / Extra Chances (5 levels) / Extra Chance per round | 1,000 / ~500 / 175 | 1,000 / ~500 / 175 |
| Boss COVID (damage test after the last wave) | 2.00 billion HP | 328 million HP |
| Classic Mode damage-test boss | 2.00 billion HP | 328 million HP |
| Extreme creeps | ground waves 17+ | ground **and air** waves 17+ |

### Damage table (unchanged)

| Attack \ Armor | Small | Medium | Large | Fort | Normal | Hero | Divine | Unarmored |
|---|--:|--:|--:|--:|--:|--:|--:|--:|
| siege | 0.7 | 0.7 | 0.7 | 1.7 | 0.7 | 0.7 | 0.75 | 1.5 |
| chaos | 0.5 | 1 | 0.6 | 0.7 | 1.6 | 1 | 0.75 | 1.2 |
| hero | 1.8 | 0.8 | 1 | 0.5 | 1 | 1 | 0.75 | 0.8 |
| magic | 1 | 1.9 | 0.8 | 0.7 | 1 | 0.4 | 0.75 | 1 |
| normal | 1.2 | 1 | 1.6 | 1 | 0.6 | 1 | 0.75 | 0.2 |
| pierce | 0.8 | 0.8 | 0.8 | 0.8 | 0.8 | 0.8 | 0.75 | 1.75 |
| spells | 1 | 1 | 1 | 1 | 1 | 1.75 | 0.75 | 1 |

## Towers and slates

### T1 Chipped (8)

| Tower | Upgrade price | Path | Damage | CD | Range | Attack | Targets | Crit | DPS | Aura | DPS per 1k gold (v8.7) |
|---|--:|--:|--:|--:|--:|---|---|---|--:|---|--:|
| Chipped Amethyst | 0 | 0 | 9–10 | 0.8 | 1,000 | pierce | AIR only | — | 12 | — | — |
| Chipped Aquamarine | 0 | 0 | 6–7 | 0.5 | 350 | magic | air+ground | — | 13 | — | — |
| Chipped Diamond | 0 | 0 | 7–8 | 0.8 | 700 | normal | ground only | 25%×2 | 12 | — | — |
| Chipped Emerald | 0 | 0 | 6–7 | 0.8 | 400 | siege | air+ground | — | 8 | — | — |
| Chipped Opal | 0 | 0 | 6 | 0.8 | 700 | magic | air+ground | — | 7 | — | — |
| Chipped Ruby | 0 | 0 | 6 | 0.1 | 800 | hero | air+ground | — | 60 | — | — |
| Chipped Sapphire | 0 | 0 | 7–8 | 0.8 | 600 | spells | air+ground | — | 9 | — | — |
| Chipped Topaz | 0 | 0 | 11 | 0.8 | 400 | chaos | air+ground | — | 14 | — | — |

<details><summary>Abilities and tooltips (v8.7)</summary>

* **Chipped Amethyst** (`h004`): —  
  _Abilities_: Amethyst Abilities
* **Chipped Aquamarine** (`h03T`): —  
  _Abilities_: Aquamarine Abilities
* **Chipped Diamond** (`h000`): —  
  _Abilities_: Diamond Abilities
* **Chipped Emerald** (`h002`): —  
  _Abilities_: Emerald Abilities
* **Chipped Opal** (`h003`): —  
  _Abilities_: Opal Abilities lv1 Chipped
* **Chipped Ruby** (`h005`): —  
  _Abilities_: Ruby Abilities
* **Chipped Sapphire** (`h001`): —  
  _Abilities_: Sapphire Abilities
* **Chipped Topaz** (`e000`): —  
  _Abilities_: Topaz Abilities

</details>

### T1 Flawed (8)

| Tower | Upgrade price | Path | Damage | CD | Range | Attack | Targets | Crit | DPS | Aura | DPS per 1k gold (v8.7) |
|---|--:|--:|--:|--:|--:|---|---|---|--:|---|--:|
| Flawed Amethyst | 0 | 0 | 19–22 | 1 | 1,200 | pierce | AIR only | — | 20 | — | — |
| Flawed Aquamarine | 0 | 0 | 14–15 | 0.5 | 400 | magic | air+ground | — | 29 | — | — |
| Flawed Diamond | 0 | 0 | 12–14 | 1 | 700 | normal | ground only | 25%×2 | 16 | — | — |
| Flawed Emerald | 0 | 0 | 14–15 | 1 | 700 | siege | air+ground | — | 14 | — | — |
| Flawed Opal | 0 | 0 | 14 | 1 | 700 | magic | air+ground | — | 14 | — | — |
| Flawed Ruby | 0 | 0 | 15–17 | 1 | 800 | hero | air+ground | — | 16 | — | — |
| Flawed Sapphire | 0 | 0 | 14–15 | 1 | 750 | spells | air+ground | — | 14 | — | — |
| Flawed Topaz | 0 | 0 | 22 | 1 | 500 | chaos | air+ground | — | 22 | — | — |

<details><summary>Abilities and tooltips (v8.7)</summary>

* **Flawed Amethyst** (`h007`): —  
  _Abilities_: Amethyst Abilities
* **Flawed Aquamarine** (`h03S`): —  
  _Abilities_: Aquamarine Abilities
* **Flawed Diamond** (`h008`): —  
  _Abilities_: Diamond Abilities
* **Flawed Emerald** (`h009`): —  
  _Abilities_: Emerald Abilities
* **Flawed Opal** (`h00A`): —  
  _Abilities_: Opal Abilities lv2 Flawed
* **Flawed Ruby** (`h00C`): —  
  _Abilities_: Ruby Abilities
* **Flawed Sapphire** (`h00B`): —  
  _Abilities_: Sapphire Abilities
* **Flawed Topaz** (`e001`): —  
  _Abilities_: Topaz Abilities

</details>

### T1 Normal (8)

| Tower | Upgrade price | Path | Damage | CD | Range | Attack | Targets | Crit | DPS | Aura | DPS per 1k gold (v8.7) |
|---|--:|--:|--:|--:|--:|---|---|---|--:|---|--:|
| Amethyst | 0 | 0 | 32–34 | 1 | 1,600 | pierce | AIR only | — | 33 | — | — |
| Aquamarine | 0 | 0 | 22–24 | 0.5 | 500 | magic | air+ground | — | 46 | — | — |
| Diamond | 0 | 0 | 21–24 | 1 | 1,000 | normal | ground only | 25%×2 | 28 | — | — |
| Emerald | 0 | 0 | 21–26 | 1 | 600 | siege | air+ground | — | 24 | — | — |
| Opal | 0 | 0 | 22 | 1 | 800 | magic | air+ground | — | 22 | — | — |
| Ruby | 0 | 0 | 25–28 | 1 | 800 | hero | air+ground | — | 26 | — | — |
| Sapphire | 0 | 0 | 21–24 | 1 | 800 | spells | air+ground | — | 22 | — | — |
| Topaz | 0 | 0 | 33 | 1 | 500 | chaos | air+ground | — | 33 | — | — |

<details><summary>Abilities and tooltips (v8.7)</summary>

* **Amethyst** (`h00H`): —  
  _Abilities_: Amethyst Abilities
* **Aquamarine** (`h03R`): —  
  _Abilities_: Aquamarine Abilities
* **Diamond** (`h00I`): —  
  _Abilities_: Diamond Abilities
* **Emerald** (`h00J`): —  
  _Abilities_: Emerald Abilities
* **Opal** (`h00K`): —  
  _Abilities_: Opal Abilities lv3 Normal
* **Ruby** (`h00M`): —  
  _Abilities_: Ruby Abilities
* **Sapphire** (`h00L`): —  
  _Abilities_: Sapphire Abilities
* **Topaz** (`e002`): —  
  _Abilities_: Topaz Abilities

</details>

### T2 Flawless (8)

| Tower | Upgrade price | Path | Damage | CD | Range | Attack | Targets | Crit | DPS | Aura | DPS per 1k gold (v8.7) |
|---|--:|--:|--:|--:|--:|---|---|---|--:|---|--:|
| Flawless Amethyst | 0 | 0 | 46–51 | 1 | 1,350 | pierce | AIR only | — | 48 | — | — |
| Flawless Aquamarine | 0 | 0 | 31–34 | 0.5 | 600 | magic | air+ground | — | 65 | — | — |
| Flawless Diamond | 0 | 0 | 31–34 | 1 | 700 | normal | ground only | 25%×2 | 41 | — | — |
| Flawless Emerald | 0 | 0 | 32–35 | 1 | 700 | siege | air+ground | — | 34 | — | — |
| Flawless Opal | 0 | 0 | 33 | 1 | 900 | magic | air+ground | — | 33 | — | — |
| Flawless Ruby | 0 | 0 | 36–40 | 1 | 800 | hero | air+ground | — | 38 | — | — |
| Flawless Sapphire | 0 | 0 | 33–37 | 1 | 800 | spells | air+ground | — | 35 | — | — |
| Flawless Topaz | 0 | 0 | 44 | 1 | 500 | chaos | air+ground | — | 44 | — | — |

<details><summary>Abilities and tooltips (v8.7)</summary>

* **Flawless Amethyst** (`h00N`): —  
  _Abilities_: Amethyst Abilities
* **Flawless Aquamarine** (`h03U`): —  
  _Abilities_: Aquamarine Abilities
* **Flawless Diamond** (`h00O`): —  
  _Abilities_: Diamond Abilities
* **Flawless Emerald** (`h00S`): —  
  _Abilities_: Emerald Abilities
* **Flawless Opal** (`h00P`): —  
  _Abilities_: Opal Abilities lv4 Flawless
* **Flawless Ruby** (`h00R`): —  
  _Abilities_: Ruby Abilities
* **Flawless Sapphire** (`h00Q`): —  
  _Abilities_: Sapphire Abilities
* **Flawless Topaz** (`e003`): —  
  _Abilities_: Topaz Abilities

</details>

### T2 Perfect (8)

| Tower | Upgrade price | Path | Damage | CD | Range | Attack | Targets | Crit | DPS | Aura | DPS per 1k gold (v8.7) |
|---|--:|--:|--:|--:|--:|---|---|---|--:|---|--:|
| Perfect Amethyst | 0 | 0 | 66–76 | 1 | 1,200 | pierce | AIR only | — | 71 | — | — |
| Perfect Aquamarine | 0 | 0 | 50–64 | 0.5 | 700 | magic | air+ground | — | 114 | — | — |
| Perfect Diamond | 0 | 0 | 55–59 | 1 | 1,000 | normal | ground only | 25%×2 | 71 | — | — |
| Perfect Emerald | 0 | 0 | 55–62 | 1 | 800 | siege | air+ground | — | 58 | — | — |
| Perfect Opal | 0 | 0 | 50 | 1 | 1,000 | magic | air+ground | — | 50 | — | — |
| Perfect Ruby | 0 | 0 | 55–64 | 1 | 1,200 | hero | air+ground | — | 60 | — | — |
| Perfect Sapphire | 0 | 0 | 55–65 | 1 | 1,000 | spells | air+ground | — | 60 | — | — |
| Perfect Topaz | 0 | 0 | 66 | 1 | 600 | chaos | air+ground | — | 66 | — | — |

<details><summary>Abilities and tooltips (v8.7)</summary>

* **Perfect Amethyst** (`h00V`): —  
  _Abilities_: Amethyst Abilities
* **Perfect Aquamarine** (`h03V`): —  
  _Abilities_: Aquamarine Abilities
* **Perfect Diamond** (`h00Y`): —  
  _Abilities_: Diamond Abilities
* **Perfect Emerald** (`h00U`): —  
  _Abilities_: Emerald Abilities
* **Perfect Opal** (`h00X`): —  
  _Abilities_: Opal Abilities lv5 Perfect
* **Perfect Ruby** (`h00T`): —  
  _Abilities_: Ruby Abilities
* **Perfect Sapphire** (`h00W`): —  
  _Abilities_: Sapphire Abilities
* **Perfect Topaz** (`e004`): —  
  _Abilities_: Topaz Abilities

</details>

### T3 Special (42)

| Tower | Upgrade price | Path | Damage | CD | Range | Attack | Targets | Crit | DPS | Aura | DPS per 1k gold (v8.7) |
|---|--:|--:|--:|--:|--:|---|---|---|--:|---|--:|
| Jade | 0 | 0 | 30–35 | 0.5 | 800 | magic | air+ground | — | 65 | — | — |
| Malachite | 0 | 0 | 9 | 0.5 | 600 | siege | air+ground | — | 18 | — | — |
| Red Crystal | 0 | 0 | 50–75 | 0.8 | 1,300 | pierce | AIR only | — | 78 | — | — |
| Silver | 0 | 0 | 20–25 | 1 | 600 | spells | air+ground | — | 22 | — | — |
| Star Ruby | 0 | 0 | 38–43 | 1 | 800 | normal | air+ground | — | 40 | — | — |
| Sterling Silver | 25 | 25 | 70 | 1 | 800 | spells | air+ground | — | 70 | — | 2,800 |
| Vivid Malachite | 25 | 25 | 22 | 0.5 | 700 | siege | air+ground | — | 44 | — | 1,760 |
| Star | 30 | 30 | 60–65 | 1 | 800 | normal | air+ground | — | 62 | — | 2,067 |
| China Jade | 45 | 45 | 50 | 0.5 | 800 | magic | air+ground | — | 100 | — | 2,222 |
| Red Facet | 50 | 50 | 100–150 | 0.8 | 1,400 | pierce | AIR only | — | 156 | — | 3,120 |
| Black Opal | 100 | 100 | 75 | 1 | 800 | magic | air+ground | — | 75 | +20% | 750 |
| Blood Stone | 100 | 100 | 200 | 1.5 | 700 | hero | air+ground | — | 133 | — | 1,330 |
| Dark Emerald | 100 | 100 | 90–140 | 0.8 | 600 | siege | air+ground | — | 144 | — | 1,440 |
| Gold | 100 | 100 | 160–190 | 1 | 800 | pierce | air+ground | 25%×2 | 219 | — | 2,190 |
| Paraiba Tourmaline | 100 | 100 | 50 | 0.75 | 850 | magic | air+ground | — | 67 | — | 670 |
| Pink Diamond | 100 | 100 | 250–275 | 0.75 | 800 | normal | ground only | 10%×5 | 490 | — | 4,900 |
| Uranium 238 | 100 | 100 | — | 1 | 800 | magic | ground only | — | — | — | — |
| Yellow Sapphire | 100 | 100 | 100 | 1 | 800 | spells | air+ground | — | 100 | — | 1,000 |
| Rose Quartz Crystal | 200 | 250 | 600 | 0.8 | 1,500 | pierce | AIR only | — | 750 | — | 3,000 |
| Star Yellow Sapphire | 180 | 280 | 500 | 0.8 | 900 | spells | air+ground | — | 625 | +20% | 2,232 |
| Uranium 235 | 190 | 290 | 200 | 1 | 900 | magic | air+ground | — | 200 | — | 690 |
| Lucky China Jade | 250 | 295 | 90 | 0.35 | 900 | magic | air+ground | 5%×8 → **5%×5** | 347 → **309** | — | 1,047 |
| Ancient Blood Stone | 200 | 300 | 900 → **371** | 0.8 | 900 | hero | air+ground | 10%×10 → **10%×2** | 2,137 → **510** | +40% → **+20%** | 1,700 |
| Mighty Malachite | 280 | 305 | 66 | 0.55 | 800 | siege | air+ground | — | 120 | — | 393 |
| Silver Knight | 290 | 315 | 250 | 1 | 1,000 | spells | air+ground | — | 250 | — | 794 |
| Fire Star | 290 | 320 | 200 | 0.5 | 600 | hero | air+ground | — | 400 | — | 1,250 |
| Enchanted Emerald | 225 | 325 | 350–400 | 0.7 | 700 | siege | air+ground | 10%×10 + 25%×8 → **10%×5 + 25%×5** | 1,862 → **1,232** | — | 3,791 |
| Mystic Black Opal | 275 | 375 | 170 | 1 | 1,000 | magic | air+ground | — | 170 | +40% → **+25%** | 453 |
| Paraiba Tourmaline Facet | 275 | 375 | 600 | 0.75 | 900 | magic | air+ground | — | 800 | — | 2,133 |
| Great Pink Diamond | 300 | 400 | 2,000 → **443** | 0.65 | 1,000 | normal | ground only | 15%×20 → **15%×5.1** | 11,846 → **1,101** | — | 2,752 |
| Egyptian Gold | 400 | 500 | 500 | 0.75 | 800 | pierce | air+ground | 30%×2 → **30%×2.5** | 867 → **967** | — | 1,934 |
| Ultimate Sapphire I | 3,000 → **415** | 3,280 → **695** | 600 → **720** | 0.8 | 1,200 | spells | air+ground | 50%×25 → **30%×5** | 9,750 → **1,980** | +100% → **+25%** | 2,849 |
| BIG Opal | 1,000 → **330** | 1,375 → **705** | 300 → **781** | 0.6 | 1,200 | magic | air+ground | 10%×20 → **10%×5** | 1,450 → **1,822** | +100% → **+30%** | 2,584 |
| Dimas Barbosa | 1,000 → **330** | 1,375 → **705** | 700 → **690** | 0.5 | 1,000 | magic | air+ground | 40%×10 → **30%×5** | 6,440 → **3,036** | — | 4,306 |
| Egyptian Diamond | 2,000 → **495** | 2,500 → **995** | 500 → **1,313** | 0.75 | 800 | pierce | air+ground | 50%×25 + 30%×2 → **32%×5 + 30%×2** | 8,767 → **4,349** | — | 4,371 |
| Ultimate Sapphire II | 3,000 → **415** | 6,280 → **1,110** | 600 → **1,151** | 0.8 | 1,200 | spells | air+ground | 50%×50 → **33%×5.3** | 19,125 → **3,480** | +200% → **+35%** | 3,135 |
| Ultimate Sapphire III | 3,000 → **415** | 9,280 → **1,525** | 700 → **1,547** | 0.8 | 1,200 | spells | air+ground | 50%×120 → **35%×5.5** | 52,937 → **4,979** | +300% → **+40%** | 3,265 |
| Atomic | 12,000 → **1,240** | 12,290 → **1,530** | 666 → **783** | 0.5 → **0.2** | 900 | chaos | air+ground | 50%×500 → **30%×5** | 333,666 → **8,613** | — | 5,629 |
| Ultimate Sapphire IV | 6,000 → **495** | 15,280 → **2,020** | 700 → **2,042** | 0.8 | 1,200 | spells | air+ground | 50%×200 → **36%×5.6** | 87,937 → **6,779** | +400% → **+50%** | 3,356 |
| Serendibite | 8,000 → **1,030** | 10,500 → **2,025** | 7,000 → **5,016** | 1.5 | 1,200 | pierce | air+ground | 44%×55 → **35%×5.5** | 115,547 → **8,611** | +200% + +100% + +100% → **+50%** | 4,252 |
| Ultimate Sapphire V | 6,000 → **495** | 21,280 → **2,515** | 800 → **2,431** | 0.8 | 1,200 | spells | air+ground | 60%×350 → **38%×5.8** | 210,400 → **8,581** | +500% → **+55%** | 3,412 |
| Ultimate MAX | 6,000 → **495** | 27,280 → **3,010** | 8,000 → **2,768** | 0.8 | 1,200 | spells | air+ground | 60%×60 → **40%×6** | 364,000 → **10,380** | +600% → **+60%** | 3,449 |

<details><summary>Abilities and tooltips (v8.7)</summary>

* **Jade** (`h018`): —  
  _Abilities_: Jade Abilities
* **Malachite** (`h03X`): —  
  _Abilities_: Malachite Abilities
* **Red Crystal** (`h029`): —  
  _Abilities_: Red Crystal Abilities
* **Silver** (`h01A`): —  
  _Abilities_: Silver Abilities
* **Star Ruby** (`h016`): —  
  _Abilities_: Star Ruby Abilities
* **Sterling Silver** (`h02O`): Damage: 70 Cooldown: 1 second Abilities: Cold splash damage. Range: 800  
  _Abilities_: Silver Abilities
* **Vivid Malachite** (`h03Y`): Damage: 22 Cooldown: 0.5 Seconds Abilities: Attacks 4 targets within 800 range. Range: 700  
  _Abilities_: V Malachite Abilities
* **Star** (`h02M`): Abilities: 50 damage per second to units within 800 range.  
  _Abilities_: Blood Star Abilities
* **China Jade** (`h02L`): Damage: 50 Cooldown: 0.5 seconds Abilities: Slows targets 50% for 3 seconds. Range: 800  
  _Abilities_: China Jade Abilities
* **Red Facet** (`h02J`): —  
  _Abilities_: Red Facet Abilities
* **Black Opal** (`h015`): —  
  _Abilities_: Black Opal Abilities
* **Blood Stone** (`h01O`): From this gem, you can upgrade to Hell or Extreme.  
  _Abilities_: Blood Stone Abilities
* **Dark Emerald** (`h01N`): —  
  _Abilities_: Dark Emerald Abilities
* **Gold** (`h01B`): —  
  _Abilities_: Gold Abilities; Gold Abilities
* **Paraiba Tourmaline** (`h040`): —  
  _Abilities_: Paraiba Tourmaline Abilities
* **Pink Diamond** (`h017`): —  
  _Abilities_: Pink Diamond Abilities
* **Uranium 238** (`h019`): Primary defensive structure. Can learn the Magic Sentry ability. Attacks land and air units.  
  _Abilities_: Uranium Abilities; Uranium abilities burn
* **Yellow Sapphire** (`h014`): —  
  _Abilities_: Yellow Sapphire Abilities
* **Rose Quartz Crystal** (`h02Q`): Damage: 600 Cooldown: 0.8 seconds Abilities: -6 armor aura to air units. Attacks air and ground Range: 1500  
  _Abilities_: Rose Quartz Crystal Abilities 2; Rose Quartz Crystal Abilities
* **Star Yellow Sapphire** (`h02R`): Damage: 500 Cooldown: 0.8 seconds Abilities: 400 area of effect slows. Gives 20% Damage Aura to all towers within 1200 range.  
  _Abilities_: Star Yellow Sapphire Abilities 2; Star Yellow Sapphire Abilities
* **Uranium 235** (`h02N`): Add Gamma rays which will deal 200 damage per second to enemies within 900 range.  
  _Abilities_: Uranium 235 Abilities; Uranium Abilities; Uranium abilities burn
* **Lucky China Jade** (`h035`): Damage: 90 Cooldown: 0.35 seconds Abilities: Slows targets 50% for 4 seconds. Lucky charm Ability Range: 900 [Rebalanced] Avg dmg 90, ~309 DPS with crits.  
  _Abilities_: Lucky China Jade Abilities; Lucky Charm
* **Ancient Blood Stone** (`h02U`): Damage: 371 Cooldown: 0.8 second Abilities: 10% chance to x10 damage. 10% chance to cast 350 damage per second Blood lightning. Max level gives 10% chance to deal x30 damage to all enemy. [Rebalanced] Avg dmg 371, ~510 DPS with crits.  
  _Abilities_: God Blood Abilities; Ancient Bloodstone Abilities; Blood Stone Abilities
* **Mighty Malachite** (`h03Z`): Damage: 66 Cooldown: 0.55 Seconds Abilities: Attacks all targets within 800 range. Range: 800  
  _Abilities_: M Malachite Abilities
* **Silver Knight** (`h033`): Damage: 250 Cooldown: 1 second Abilities: Cold splash damage. Range: 1000  
  _Abilities_: Silver Abilities
* **Fire Star** (`e006`): Damage: 200 Cooldown: 0.5 Seconds Abilities: Attacks all targets within 600 range. Range: 600  
  _Abilities_: Fire Star Abilities
* **Enchanted Emerald** (`h02V`): Damage: 350-400 Cooldown: 0.7 seconds Abilities: 12.5% chance to stun for 1.5 seconds. 10% chance to do 5x damage. Range: 700 [Rebalanced] Avg dmg 375, ~1,232 DPS with crits.  
  _Abilities_: Big Damage Abilities; Enchanted Emerald Abilities
* **Mystic Black Opal** (`h02K`): Damage: 170 Cooldown: 1 seconds Abilities: 25% damage aura with 1200 range. Range: 1000 [Rebalanced] Avg dmg 170, ~170 DPS with crits.  
  _Abilities_: Mystic Black Opal Abilities
* **Paraiba Tourmaline Facet** (`h041`): Damage: 600 Cooldown: 0.75 seconds Abilities: -4 armor aura to ground units. 20% cast 250 damage frost nova.  
  _Abilities_: Paraiba Tourmaline Abilities
* **Great Pink Diamond** (`h02P`): Damage: 443 Cooldown: 0.65 seconds Abilities: 15% chance to do 5.1x damage. Ground units only. Range: 1000 [Rebalanced] Avg dmg 443, ~1,101 DPS with crits.  
  _Abilities_: Great Pink Diamond Abilities
* **Egyptian Gold** (`h02W`): Damage: 500 Cooldown: 0.75 seconds Abilities: 30% chance to do 2.5x damage. Desolates 8 armor. Range: 800 [Rebalanced] Avg dmg 500, ~967 DPS with crits.  
  _Abilities_: Egyptian Gold Abilities; Egyptian Gold Abilities
* **Ultimate Sapphire I** (`h052`): Damage: 720 Cooldown: 0.8 seconds Abilities: 400 area of effect slows. Gives 25% Damage Aura to all towers within 1200 range. 30% chance to do 5x damage. [Rebalanced] Avg dmg 720, ~1,980 DPS with crits.  
  _Abilities_: Ultimate Damage; Ultimate Star; Star Yellow Sapphire Abilities
* **BIG Opal** (`h059`): Damage: 781 with Abilities: 30% damage aura with 1200 range. 10% chance to do 5x damage. [Rebalanced] Avg dmg 781, ~1,822 DPS with crits.  
  _Abilities_: MAX Abilities; MAX Black Opal Abilities; MAX Abilities
* **Dimas Barbosa** (`h056`): Damage: 690 Cooldown: 0.50 seconds Abilities: -6 armor aura to ground units. 20% cast 350 damage frost nova within 30% to 5x damage. [Rebalanced] Avg dmg 690, ~3,036 DPS with crits.  
  _Abilities_: Gemstone Abilities; Infinity Stone Armor
* **Egyptian Diamond** (`h05D`): Damage: 1313 Cooldown: 0.75 seconds Abilities: 32% chance to do 5x damage. Desolates 8 armor. Buff 60% attack speed from Great Opal, Great Aquamarine. [Rebalanced] Avg dmg 1,313, ~4,349 DPS with crits.  
  _Abilities_: Opal Abilities lv6 Geat; Great Aqua Abilities; Ultimate Damage; Egyptian Gold Abilities; Egyptian Gold Abilities
* **Ultimate Sapphire II** (`h04X`): Damage: 1151 Cooldown: 0.8 seconds Abilities: 400 area of effect slows. Gives 35% Damage Aura to all towers within 1200 range. 33% chance to do 5.3x damage. [Rebalanced] Avg dmg 1,151, ~3,480 DPS with crits.  
  _Abilities_: Ultimate Damage; Ultimate Star; Star Yellow Sapphire Abilities
* **Ultimate Sapphire III** (`h053`): Damage: 1547 Cooldown: 0.8 seconds Abilities: 400 area of effect slows. Gives 40% Damage Aura to all towers within 1200 range. 35% chance to do 5.5x damage. [Rebalanced] Avg dmg 1,547, ~4,979 DPS with crits.  
  _Abilities_: Ultimate Damage; Ultimate Star; Star Yellow Sapphire Abilities
* **Atomic** (`h04Z`): Damage: 783 Cooldown: 0.20 seconds Abilities: MAX: attacks up to 10 targets within 900 range at the same time. Slows enemies within 500 range by 75%. 30% chance to do 5x damage. [Rebalanced] Avg dmg 783, ~8,613 DPS with crits.  
  _Abilities_: MAX Abilities; Uranium abilities burn; Uranium Abilities; Atomic Abilities
* **Ultimate Sapphire IV** (`h054`): Damage: 2042 Cooldown: 0.8 seconds Abilities: 400 area of effect slows. Gives 50% Damage Aura to all towers within 1200 range. 36% chance to do 5.6x damage. [Rebalanced] Avg dmg 2,042, ~6,779 DPS with crits.  
  _Abilities_: Ultimate Damage; Ultimate Star; Star Yellow Sapphire Abilities
* **Serendibite** (`h05G`): Terrible Damage and increases 50% damage to all gem within 1200 range. 35% chance to do 5.5x damage. Desolates 8 armor. Buff 60% attack speed from Great Opal, Great Aquamarine. [Rebalanced] Avg dmg 5,016, ~8,611 DPS with crits.  
  _Abilities_: Master Opal Abilities; Opal Abilities lv6 Geat; Great Aqua Abilities; Serendibite Abilities; Egyptian Gold Abilities
* **Ultimate Sapphire V** (`h055`): Damage: 2431 Cooldown: 0.8 seconds Abilities: 400 area of effect slows. Gives 55% Damage Aura to all towers within 1200 range. 38% chance to do 5.8x damage. [Rebalanced] Avg dmg 2,431, ~8,581 DPS with crits.  
  _Abilities_: Ultimate Damage; Ultimate Star; Star Yellow Sapphire Abilities
* **Ultimate MAX** (`h057`): Damage: 2768 Cooldown: 0.8 seconds Abilities: Effect slows + 20% attack speed to all gems. Gives 60% Damage Aura to all towers within 1200 range. 40% chance to do 6x damage. [Rebalanced] Avg dmg 2,768, ~10,380 DPS with crits.  
  _Abilities_: Speed all gem; Ultimate Damage; Ultimate Star; Star Yellow Sapphire Abilities

</details>

### T4 Great (8)

| Tower | Upgrade price | Path | Damage | CD | Range | Attack | Targets | Crit | DPS | Aura | DPS per 1k gold (v8.7) |
|---|--:|--:|--:|--:|--:|---|---|---|--:|---|--:|
| Great Diamond | 1,000 → **330** | 1,000 → **330** | 700 → **1,050** | 1 | 1,000 | chaos | air+ground | 25%×5 | 1,400 → **2,100** | — | 6,364 |
| Great Emerald | 1,000 → **330** | 1,000 → **330** | 500 → **1,500** | 1 | 1,000 | siege | air+ground | 10%×10 → **10%×5** | 950 → **2,100** | — | 6,364 |
| Great Ruby | 1,000 → **330** | 1,000 → **330** | 300 → **540** | 0.6 | 1,000 | hero | air+ground | 10%×10 → **10%×5** | 950 → **1,260** | +20% | 3,818 |
| Great Sapphire | 1,000 → **330** | 1,000 → **330** | 500 → **1,500** | 1 | 1,000 | spells | air+ground | 10%×10 → **10%×5** | 950 → **2,100** | — | 6,364 |
| Great Topaz | 1,000 → **330** | 1,000 → **330** | 300 → **900** | 0.6 | 1,200 | chaos | air+ground | 10%×10 → **10%×5** | 950 → **2,100** | — | 6,364 |
| Great Amethyst | 1,000 → **330** | 1,250 → **580** | 800 → **2,725** | 1 | 1,000 | pierce | air+ground | — | 800 → **2,725** | — | 4,698 |
| Great Aquamarine | 1,000 → **330** | 1,305 → **635** | 500 → **491** | 0.4 | 600 | magic | air+ground | 10%×10 → **10%×5** | 2,375 → **1,718** | +30% → **+25%** | 2,706 |
| Great Opal | 1,000 → **330** | 1,305 → **635** | 600 → **2,863** | 1 | 1,000 | magic | air+ground | — | 600 → **2,863** | — | 4,509 |

<details><summary>Abilities and tooltips (v8.7)</summary>

* **Great Diamond** (`h031`): [Rebalanced] Avg dmg 1,050, ~2,100 DPS with crits.  
  _Abilities_: Diamond Abilities
* **Great Emerald** (`h032`): —  
  _Abilities_: Big Damage Abilities; Emerald Abilities
* **Great Ruby** (`h02Y`): Damage: 540 Abilities: Any enemy within 1000 range, Great Ruby can attack 3 targets every half second. [Rebalanced] Avg dmg 540, ~1,260 DPS with crits.  
  _Abilities_: Aura Damage; Big Damage Abilities; Great Ruby Abilities
* **Great Sapphire** (`h02Z`): [Rebalanced] Avg dmg 1,500, ~2,100 DPS with crits.  
  _Abilities_: Big Damage Abilities; Sapphire Abilities
* **Great Topaz** (`e005`): —  
  _Abilities_: Big Damage Abilities; Topaz Abilities
* **Great Amethyst** (`h02X`): Damage: 2725 Abilities: The Great Amethyst destroy -6 armor of all enemy within 1000 range. [Rebalanced] Avg dmg 2,725, ~2,725 DPS with crits.  
  _Abilities_: Amor Amethyst Abilities; Amethyst Abilities
* **Great Aquamarine** (`h03W`): Damage: 491 Abilities: The Great Aquamarine gives 10% speed and 25% damage for all gem within 600 range. [Rebalanced] Avg dmg 491, ~1,718 DPS with crits.  
  _Abilities_: Aqua Damage Abilities; Great Aqua Abilities; Big Damage Abilities; M Malachite Abilities
* **Great Opal** (`h030`): Damage: 2863 Abilities: Gives 50% Speed Aura to all towers within 1500 range. [Rebalanced] Avg dmg 2,863, ~2,863 DPS with crits.  
  _Abilities_: Opal Abilities lv6 Geat; M Malachite Abilities

</details>

### T5 Yellow (top) (10)

| Tower | Upgrade price | Path | Damage | CD | Range | Attack | Targets | Crit | DPS | Aura | DPS per 1k gold (v8.7) |
|---|--:|--:|--:|--:|--:|---|---|---|--:|---|--:|
| Stone of Life | 1,000 → **330** | 1,295 → **625** | 900 → **1,998** | 1 | 900 | spells | air+ground | 10%×10 → **10%×5.2** | 1,710 → **2,837** | — | 4,539 |
| Extreme | 2,000 → **495** | 2,400 → **895** | 1,000 → **161** | 0.1 | 1,000 | pierce | air+ground | 30%×6 + 10%×10 → **30%×5.2 + 10%×5** | 32,500 → **4,089** | — | 4,569 |
| Professional King | 4,000 → **660** | 4,400 → **990** | 3,000 → **320** | 0.22 | 1,200 | spells | air+ground | 15%×15 + 10%×10 → **18%×5.3 + 10%×5** | 52,705 → **3,057** | +100% → **+50%** | 3,088 |
| Galaxy | 7,000 → **990** | 7,325 → **1,315** | 7,000 → **2,682** | 1.5 | 1,200 | siege | air+ground | 44%×44 → **30%×5.4** | 92,960 → **4,148** | +200% → **+50%** | 3,154 |
| Aura | 5,000 → **825** | 6,250 → **1,405** | — | 1 | 800 | pierce | air+ground | — | — | +100% + +100% → **+35% + +35%** | — |
| Legend | 4,000 → **660** | 6,400 → **1,555** | 6,000 → **2,934** | 1.5 | 1,200 | hero | air+ground | 50%×60 → **33%×5.5** | 122,000 → **4,861** | +100% → **+50%** | 3,126 |
| Aura level 2 | 5,000 → **825** | 11,250 → **2,230** | — | 0.9 | 700 | pierce | air+ground | — | — | +300% + +300% → **+50% + +50%** | — |
| Universe | 7,000 → **990** | 14,325 → **2,305** | 8,000 → **5,063** | 0 → **1.5** | 1,200 | siege | air+ground | 10%×100 → **33%×5.7** | 0 → **8,610** | +200% → **+55%** | 3,735 |
| Secret gem | 8,000 → **1,030** | 14,400 → **2,585** | 7,000 → **9,468** | 3 | 1,400 | chaos | air+ground | 35%×350 → **36%×5.8** | 287,350 → **8,610** | +100% → **+55%** | 3,331 |
| Aura Max | 5,000 → **825** | 16,250 → **3,055** | 5,000 → **4,834** | 1 | 1,000 | pierce | air+ground | 50%×55 → **30%×5** | 140,000 → **10,635** | +300% + +300% → **+55% + +50%** | 3,481 |

<details><summary>Abilities and tooltips (v8.7)</summary>

* **Stone of Life** (`h04A`): Damage: 1998 Abilities: 10% chance to x10 damage to enemy within 900 range, Stone of Life can attack 3 targets every second. [Rebalanced] Avg dmg 1,998, ~2,837 DPS with crits.  
  _Abilities_: Big Damage Abilities; Stone Abilities; Sapphire Abilities; Lucky China Jade Abilities
* **Extreme** (`h04T`): Damage: 161 and gives 20% attack speed to all gem. [Rebalanced] Avg dmg 161, ~4,089 DPS with crits.  
  _Abilities_: EX Abilities; Speed all gem; Big Damage Abilities
* **Professional King** (`n00H`): Damage: 320 Abilities: 50% damage aura with 1200 range. [Rebalanced] Avg dmg 320, ~3,057 DPS with crits.  
  _Abilities_: King Abilities; Big Damage Abilities; Stone of Bryvx Abilities
* **Galaxy** (`h058`): Damage: 2682 Abilities: Galaxy gives 20% attack speed within 1200 range and 30% chance to do 5.4x damage. [Rebalanced] Avg dmg 2,682, ~4,148 DPS with crits.  
  _Abilities_: Galaxy Abilities; Magic Buff Abilities; Speed all gem
* **Aura** (`hatw`): Abilities: Aura within 800 range destroy -6 armor of all enemy and gives 60% attack speed and 70% damage by Control and 70% damage by Stone to all towers.  
  _Abilities_: Great Aqua Abilities; Aura Amor Abilities; Aura Damage Legen lv1; Aura Damage lv1; Aura Speed Abilities
* **Legend** (`h04W`): Legend 33% Chance to do 5.5x damage and increases 50% damage to all gem. [Rebalanced] Avg dmg 2,934, ~4,861 DPS with crits.  
  _Abilities_: Max Damage Abilities; Max Legend Abilities; Speed all gem
* **Aura level 2** (`h050`): Abilities: Aura within 800 range destroy -6 armor of all enemy and gives 60% attack speed and 100% damage by Control and 100% damage by Stone to all towers.  
  _Abilities_: Great Aqua Abilities; Aura Amor Abilities; Aura Damage Legen lv2; Aura Damage lv2; Aura Speed Abilities
* **Universe** (`h05B`): Abilities: Universe gives 20% attack speed within 1200 range and 55% damage to all gems. 33% Chance to do 5.7x damage [Rebalanced] Avg dmg 5,063, ~8,610 DPS with crits.  
  _Abilities_: Universe Abilities; Magic Buff Abilities; Speed all gem
* **Secret gem** (`h05C`): Abilities: Secret gem gives 20% attack speed and increase 55% damage within 1200 range and 36% to 5.8x damage. [Rebalanced] Avg dmg 9,468, ~8,610 DPS with crits.  
  _Abilities_: Max Damage Abilities; Secret Abilities; Speed all gem
* **Aura Max** (`h051`): Damage: 4834 Abilities: Aura within 1600 range gives 60% attack speed and 105% damage by Control and 105% damage by Stone to all towers. 50% with 55x damage. [Rebalanced] Avg dmg 4,834, ~10,635 DPS with crits.  
  _Abilities_: Aura Max Abilities; Great Aqua Abilities; Aura Damage lv3; Aura Damage Legen lv3; Aura Amor Abilities; Aura Speed Abilities

</details>

### T6 Red (god) (6)

| Tower | Upgrade price | Path | Damage | CD | Range | Attack | Targets | Crit | DPS | Aura | DPS per 1k gold (v8.7) |
|---|--:|--:|--:|--:|--:|---|---|---|--:|---|--:|
| Helltaker | 1,000 → **330** | 1,295 → **625** | 1,000 | 0 | 1,200 | siege | air+ground | — → **8%×5.2** | — | +100% → **+25%** | — |
| Bloody Sovereign's Orb | 5,000 → **1,030** | 5,300 → **1,330** | 2,000 → **3,131** | 0.8 | 900 | hero | air+ground | 50%×50 → **30%×5** | 63,750 → **8,610** | +200% → **+50%** | 6,474 |
| Master Opal | 8,000 → **1,030** | 9,375 → **1,735** | 7,000 → **3,557** | 1.5 | 1,200 | magic | air+ground | 60%×68 → **30%×5.5** | 192,267 → **5,573** | +200% → **+50%** | 3,212 |
| Infinity Stone | 10,000 → **1,155** | 11,375 → **1,860** | 7,000 → **6,059** | 1.5 | 1,200 | magic | air+ground | 60%×90 → **33%×5.5** | 253,867 → **10,038** | — | 5,397 |
| GOD Shadow | 6,000 → **1,030** | 10,400 → **2,020** | 7,000 → **5,426** | 1.5 | 1,200 | spells | air+ground | 66%×77 → **30%×5.6** | 238,747 → **8,609** | +200% → **+55%** | 4,262 |
| Hero Opal | 8,000 → **1,030** | 17,375 → **2,765** | 8,000 → **5,343** | 1.5 | 1,200 | magic | air+ground | 66%×88 → **33%×5.9** | 311,573 → **9,322** | +400% → **+55%** | 3,371 |

<details><summary>Abilities and tooltips (v8.7)</summary>

* **Helltaker** (`h04V`): From Helltaker, you can upgrades to God Gem or Pro Gem.  
  _Abilities_: Helltaker Speed; Helltaker Damage; Lucky Charm; Lucky China Jade Abilities
* **Bloody Sovereign's Orb** (`h05E`): Damage: 3131 Cooldown: 0.8 seconds Abilities: Sovereign's Orb 30% Chance to do 5x damage and increases 50% damage to all gem within 1200 range. [Rebalanced] Avg dmg 3,131, ~8,610 DPS with crits.  
  _Abilities_: God Damage Abilities; Sovereign's Orb Abilities; Blood Stone Abilities
* **Master Opal** (`h05A`): Terrible Damage and increases 50% damage to all gem within 1200 range. [Rebalanced] Avg dmg 3,557, ~5,573 DPS with crits.  
  _Abilities_: Master Opal Abilities; Master Abilities; MAX Abilities
* **Infinity Stone** (`h04S`): Abilities: -6 armor aura to ground units. 20% cast 350 damage frost nova within 33% to 5.5x damage. [Rebalanced] Avg dmg 6,059, ~10,038 DPS with crits.  
  _Abilities_: Infinity Stone Abilities; Infinity Stone Armor
* **GOD Shadow** (`h04Y`): Terrible Damage and increases 55% damage to all gem within 1200 range. [Rebalanced] Avg dmg 5,426, ~8,609 DPS with crits.  
  _Abilities_: God Damage Abilities; God Abilities
* **Hero Opal** (`h05F`): Terrible Damage and increases 55% damage to all gem within 1200 range. 33% Chance to do 5.9x damage [Rebalanced] Avg dmg 5,343, ~9,322 DPS with crits.  
  _Abilities_: Hero Opal Abilities; Hero Abilities; MAX Abilities

</details>

### Slate (12)

| Tower | Upgrade price | Path | Damage | CD | Range | Attack | Targets | Crit | DPS | Aura | DPS per 1k gold (v8.7) |
|---|--:|--:|--:|--:|--:|---|---|---|--:|---|--:|
| Air Slate | 0 | 0 | 40 | 0.5 | 130 | normal | ground only | — | 80 | — | — |
| Ancient Slate | 0 | 0 | 2 | 0.05 | 130 | normal | air+ground | — | 40 | — | — |
| Damage Slate | 0 | 0 | — | 0.05 | 600 | normal | ground only | — | — | — | — |
| Elder Slate | 0 | 0 | 200 | 0.33 | 390 | spells | air+ground | — | 606 | — | — |
| Hold Slate | 0 | 0 | — | 0.05 | 115 | chaos | ground only | — | — | — | — |
| Opal Vein Slate | 0 | 0 | 99 | 0.5 | 130 | magic | air+ground | — | 198 | — | — |
| Poison Slate | 0 | 0 | 100 | 0.05 | 300 | siege | air+ground | — | 2,000 | — | — |
| Range Slate | 0 | 0 | 60 | 0.5 | 600 | hero | air+ground | — | 120 | — | — |
| Slow Slate | 0 | 0 | 100 | 0.5 | 150 | normal | ground only | — | 200 | — | — |
| Spell Slate | 0 | 0 | 99 | 0.5 | 300 | magic | air+ground | — | 198 | — | — |
| Viper Slate | 0 | 0 | 120 | 0.5 | 800 | hero | air+ground | — | 240 | +20…200% → **+5…50%** | — |
| Wraith Slate | 0 | 0 | 300 | 0.3 | 200 | hero | air+ground | — | 1,000 | — | — |

<details><summary>Abilities and tooltips (v8.7)</summary>

* **Air Slate** (`n000`): —  
  _Abilities_: x AirSlate Abilities
* **Ancient Slate** (`n003`): —  
  _Abilities_: x Ancient Slate Abilities
* **Damage Slate** (`n00C`): —  
  _Abilities_: x Damage Slate Abilities
* **Elder Slate** (`n00A`): —  
  _Abilities_: x Elder Slate Abilities
* **Hold Slate** (`n002`): —  
  _Abilities_: x Hold Slate Abilities
* **Opal Vein Slate** (`n004`): —  
  _Abilities_: x Aura Slate Abilities
* **Poison Slate** (`n008`): —  
  _Abilities_: x Poison Slate Abilities
* **Range Slate** (`n00E`): —  
  _Abilities_: x Range Slate Abilities
* **Slow Slate** (`n001`): —  
  _Abilities_: x Slow Slate Abilities
* **Spell Slate** (`n009`): —  
  _Abilities_: x Spell Slate Abilities
* **Viper Slate** (`n00F`): —  
  _Abilities_: x Viper Slate Abilities 3; x Viper Slate Abilities; x Viper Slate Abilities 2
* **Wraith Slate** (`n005`): —  
  _Abilities_: x Wraith State Abilities; x Wraith Slate Abilities

</details>

## Creep waves

10 creeps spawn per wave, 1.5 s apart, including the 'Summon' boss waves (7, 14, 21, 28, 35, 42, 49). A leaking creep costs **Lives** equal to its point value. Difficulty changes creep armor by aura: Easy −8, Normal −2, Hard +8, Extreme +12. In Extreme the creep is replaced by the *Extreme* column from wave 17 (v7.9: ground waves only; v8.7: air waves too).

| Wave | Creep | Kind | HP | Eff. HP (Normal) | Armor | Armor type | Extreme creep | Extreme HP | Extreme armor | Speed | Bounty | Lives | Gold that wave | Gold so far |
|--:|---|---|--:|--:|--:|---|---|--:|--:|--:|--:|--:|--:|--:|
| 1 | Summon Egg | ground | 10 | 11 | 0 | normal | — | — | — | 265 | 1 | 1 | 17 → **24** | 27 → **34** |
| 2 | Mini Gecko | ground | 25 | 28 | 0 | medium | — | — | — | 265 | 1 | 1 | 19 → **28** | 46 → **62** |
| 3 | Cute Chicken | ground | 50 | 56 | 0 | heavy | — | — | — | 265 | 1 | 1 | 21 → **32** | 67 → **94** |
| 4 | Bat | air | 100 | 51 | 0 | none | — | — | — | 230 | 2 | 2 | 33 → **46** | 100 → **140** |
| 5 | Rockmen | ground | 100 | 112 | 0 | fort | — | — | — | 200 | 2 | 2 | 35 → **50** | 135 → **190** |
| 6 | Bigger Rockmen | ground | 150 | 168 | 0 | fort | — | — | — | 275 | 2 | 2 | 37 → **54** | 172 → **244** |
| 7 | Summon | boss | 444 | 227 | 0 | none | — | — | — | 285 | 20 | 2 | 219 → **238** | 391 → **482** |
| 8 | Flying Machine | air | 260 | 133 | 0 | none | — | — | — | 230 | 4 | 3 | 61 → **82** | 452 → **564** |
| 9 | Hoodsmen | ground | 230 | 258 | 0 | heavy | — | — | — | 285 | 3 | 3 | 53 → **76** | 505 → **640** |
| 10 | Merc | ground | 450 | 531 | 1 | hero | — | — | — | 285 | 3 | 3 | 55 → **80** | 560 → **720** |
| 11 | Giant Slug | ground | 530 | 625 | 1 | fort | — | — | — | 285 | 3 | 3 | 57 → **84** | 617 → **804** |
| 12 | Green Dragon | air | 600 | 323 | 1 | none | — | — | — | 250 | 5 | 4 | 79 → **108** | 696 → **912** |
| 13 | Long spider | ground | 750 | 884 | 1 | normal | — | — | — | 295 | 4 | 4 | 71 → **102** | 767 → **1,014** |
| 14 | Summon | boss | 4,567 | 5,386 | 1 | medium | — | — | — | 295 | 30 | 4 | 333 → **366** | 1,100 → **1,380** |
| 15 | Demon | ground | 1,050 | 1,238 | 1 | small | — | — | — | 295 | 4 | 4 | 75 → **110** | 1,175 → **1,490** |
| 16 | Bird | air | 1,300 | 701 | 1 | none | — | — | — | 250 | 6 | 5 | 97 → **134** | 1,272 → **1,624** |
| 17 | Raider | ground | 1,050 | 1,238 | 1 | small | Extreme Raider | 1,350 → **4,940** | 1 | 295 | 5 | 5 | 89 → **128** | 1,361 → **1,752** |
| 18 | Razormane | ground | 1,200 | 647 | 1 | none | Extreme Razormane | 1,440 → **5,260** | 1 | 300 | 5 | 5 | 91 → **132** | 1,452 → **1,884** |
| 19 | Water | ground | 1,500 | 1,769 | 1 | hero | Extreme Water | 2,040 → **7,460** | 1 | 300 | 5 | 5 | 93 → **136** | 1,545 → **2,020** |
| 20 | Tamed Bird | air | 4,200 | 2,264 | 1 | none | Extreme Tamed Bird | — → **10,600** | — → **1** | 280 | 7 | 6 | 115 → **160** | 1,660 → **2,180** |
| 21 | Summon | boss | 23,456 | 29,320 | 2 | heavy | Summon | 23,456 → **66,000** | 2 | 315 | 60 | 6 | 647 → **694** | 2,307 → **2,874** |
| 22 | Mine Cart | ground | 1,950 | 2,438 | 2 | fort | Extreme Mine Cart | 2,700 → **9,870** | 2 | 315 | 6 | 6 | 109 → **158** | 2,416 → **3,032** |
| 23 | Dead Miner | ground | 2,250 | 2,812 | 2 | small | Extreme Dead Miner | 3,300 → **12,100** | 2 | 315 | 6 | 6 | 111 → **162** | 2,527 → **3,194** |
| 24 | Ghost Bird | air | 8,800 | 4,744 | 1 | none | Extreme Ghost Bird | — → **24,800** | — → **1** | 280 | 8 | 7 | 133 → **186** | 2,660 → **3,380** |
| 25 | Mine Disease | ground | 3,000 | 3,750 | 2 | small | Extreme Mine Disease | 4,050 → **14,800** | 2 | 335 | 7 | 7 | 125 → **180** | 2,785 → **3,560** |
| 26 | Wild Pig | ground | 3,750 | 4,688 | 2 | fort | Extreme Sb | 5,250 → **19,200** | 2 | 340 | 7 | 7 | 127 → **184** | 2,912 → **3,744** |
| 27 | Kitty | ground | 3,750 | 4,688 | 2 | hero | Extreme Kitty | 6,000 → **21,900** | 2 | 340 | 7 | 7 | 129 → **188** | 3,041 → **3,932** |
| 28 | Summon Air | boss | 22,000 | 18,606 | 10 | none | Extreme Summon Air | — → **61,900** | — → **10** | 275 | 40 | 8 | 461 → **522** | 3,502 → **4,454** |
| 29 | Turtle | ground | 5,250 | 6,562 | 2 | heavy | Extreme Turtle | 7,500 → **27,400** | 2 | 345 | 8 | 8 | 143 → **206** | 3,645 → **4,660** |
| 30 | Orge Lord | ground | 5,250 | 6,956 | 3 | fort | Extreme Orge Lord | 9,000 → **32,900** | 3 | 350 | 8 | 8 | 145 → **210** | 3,790 → **4,870** |
| 31 | Blue Panda | ground | 6,000 → **3,780** | 7,950 → **5,292** | 3 → **4** | medium | Extreme Red Panda | 9,720 → **17,100** | 3 → **4** | 350 | 8 | 8 | 147 → **214** | 3,937 → **5,084** |
| 32 | Black Dragon | air | 38,000 → **3,430** | 21,714 → **2,430** | 2 → **6** | none | Extreme Black Dragon | — → **32,000** | — → **6** | 320 | 10 | 9 | 169 → **238** | 4,106 → **5,322** |
| 33 | Warlock Orc | ground | 7,500 → **4,660** | 9,938 → **7,572** | 3 → **7** | small | Extreme Warlock Orc | 11,250 → **23,200** | 3 → **7** | 355 | 9 | 9 | 161 → **232** | 4,267 → **5,554** |
| 34 | Succubus | ground | 7,800 → **5,350** | 10,335 → **9,095** | 3 → **8** | normal | Extreme Succubus | 12,750 → **27,400** | 3 → **8** | 355 | 9 | 9 | 163 → **236** | 4,430 → **5,790** |
| 35 | Summon | boss | 234,567 → **11,400** | 961,725 → **21,090** | 40 → **10** | hero | Summon | 234,567 → **61,100** | 40 → **10** | 355 | 90 | 9 | 975 → **1,050** | 5,405 → **6,840** |
| 36 | Red Dragon | air | 66,000 → **10,900** | 37,714 → **9,592** | 2 → **11** | none | Extreme Red Dragon | — → **45,000** | — → **11** | 320 | 11 | 10 | 187 → **264** | 5,592 → **7,104** |
| 37 | Tauren | ground | 10,500 → **14,700** | 13,912 → **29,400** | 3 → **12** | normal | Extreme Tauren | 16,500 → **81,100** | 3 → **12** | 360 | 10 | 10 | 179 → **258** | 5,771 → **7,362** |
| 38 | Tauren Chief | ground | 12,000 → **16,100** | 15,900 → **34,615** | 3 → **14** | small | Extreme Tauren Chief | 18,000 → **92,500** | 3 → **14** | 365 | 10 | 10 | 181 → **262** | 5,952 → **7,624** |
| 39 | Prisoner | ground | 13,500 → **18,400** | 17,888 → **40,940** | 3 → **15** | heavy | Extreme Prisoner | 18,000 → **108,700** | 3 → **15** | 365 | 10 | 10 | 183 → **266** | 6,135 → **7,890** |
| 40 | Spirit Bird | air | 150,000 → **17,300** | 85,714 → **18,783** | 2 → **17** | none | Extreme Spirit Bird | — → **81,500** | — → **17** | 330 | 12 | 11 | 205 → **290** | 6,340 → **8,180** |
| 41 | Kon | ground | 30,000 → **23,700** | 48,750 → **58,065** | 7 → **18** | fort | Extreme Kon | 30,000 → **138,300** | 10 → **21** | 380 | 20 | 11 | 287 → **374** | 6,627 → **8,554** |
| 42 | Summon | boss | 456,789 → **49,900** | 3,928,385 → **125,998** | 100 → **19** | small | Summon | 456,789 → **318,400** | 100 → **19** | 410 | 120 | 16 | 1,289 → **1,378** | 7,916 → **9,932** |
| 43 | NecroGem | ground | 60,000 → **55,700** | 133,500 → **148,998** | 15 → **21** | normal | Extreme Mingo | 40,000 → **406,000** | 10 → **16** | 400 | 30 | 16 | 391 → **482** | 8,307 → **10,414** |
| 44 | Wisp | air | 420,000 → **59,000** | 499,200 → **74,171** | 20 → **22** | none | Extreme Wisp | — → **295,600** | — → **22** | 370 | 20 | 16 | 293 → **386** | 8,600 → **10,800** |
| 45 | Scorpion | ground | 90,000 → **82,600** | 200,250 → **233,345** | 15 → **23** | small | Extreme Tiger Bear | 60,000 → **622,000** | 10 → **18** | 400 | 40 | 18 | 495 → **590** | 9,095 → **11,390** |
| 46 | MaulMorl | ground | 120,000 → **103,200** | 267,000 → **307,020** | 15 → **25** | medium | Extreme Jax | 120,000 → **701,200** | 15 → **25** | 400 | 50 | 18 | 597 → **694** | 9,692 → **12,084** |
| 47 | PitBoss | ground | 200,000 → **138,000** | 445,000 → **420,900** | 15 → **26** | heavy | Extreme Pickled Lobster | 200,000 → **947,400** | 15 → **26** | 400 | 60 | 18 | 699 → **798** | 10,391 → **12,882** |
| 48 | Phoenix | air | 799,997 → **156,400** | 1,773,708 → **223,429** | 50 → **27** | none | Extreme Phoenix | — → **636,000** | — → **27** | 380 | 50 | 20 | 601 → **702** | 10,992 → **13,584** |
| 49 | Summon | boss | 1,099,994 → **345,900** | 14,490,588 → **1,132,822** | 150 → **29** | divine → **fort** | Summon | 1,099,994 → **2,196,500** | 150 → **29** | 500 | 150 | 20 | 1,603 → **1,706** | 12,595 → **15,290** |
| 50 | MadMiner | ground | 1,099,994 → **378,400** | 32,090,492 → **1,267,640** | 350 → **30** | divine → **fort** | Extreme BRYVX | 1,099,994 → **2,359,100** | 350 → **30** | 522 | 100 | 20 | 1,105 → **1,210** | 13,700 → **16,500** |
| 51 | Doom Guard | ground | — → **434,500** | — → **1,488,162** | — → **31** | — → **fort** | Extreme Doom Guard | — → **2,742,700** | — → **31** | 480 | 61 | 20 | — → **824** | — → **17,324** |
| 52 | Frost Wyrm | air | — → **405,400** | — → **648,640** | — → **32** | — → **none** | Extreme Frost Wyrm | — → **1,354,400** | — → **32** | 380 | 61 | 20 | — → **828** | — → **18,152** |
| 53 | Mountain Giant | ground | — → **522,200** | — → **1,866,865** | — → **33** | — → **fort** | Extreme Mountain Giant | — → **3,372,500** | — → **33** | 480 | 66 | 20 | — → **882** | — → **19,034** |
| 54 | Crypt Lord | ground | — → **572,800** | — → **2,090,720** | — → **34** | — → **fort** | Extreme Crypt Lord | — → **3,738,600** | — → **34** | 480 | 66 | 20 | — → **886** | — → **19,920** |
| 55 | Dread Lord | ground | — → **626,900** | — → **2,335,202** | — → **35** | — → **fort** | Extreme Dread Lord | — → **4,132,300** | — → **35** | 480 | 71 | 20 | — → **940** | — → **20,860** |
| 56 | Summon Azure Dragon | boss | — → **876,000** | — → **1,521,737** | — → **36** | — → **none** | Summon Azure Dragon | — → **1,905,800** | — → **36** | 360 | 151 | 25 | — → **1,744** | — → **22,604** |
| 57 | Lich King | ground | — → **792,400** | — → **3,070,550** | — → **37** | — → **fort** | Extreme Lich King | — → **5,320,200** | — → **37** | 480 | 76 | 20 | — → **998** | — → **23,602** |
| 58 | Demon Hunter | ground | — → **865,200** | — → **3,417,540** | — → **38** | — → **fort** | Extreme Demon Hunter | — → **5,858,700** | — → **38** | 480 | 76 | 20 | — → **1,002** | — → **24,604** |
| 59 | Fallen Paladin | ground | — → **943,000** | — → **3,795,575** | — → **39** | — → **fort** | Extreme Fallen Paladin | — → **6,437,700** | — → **39** | 480 | 81 | 20 | — → **1,056** | — → **25,660** |
| 60 | Chimaera | air | — → **874,700** | — → **1,639,438** | — → **40** | — → **none** | Extreme Chimaera | — → **2,360,800** | — → **40** | 380 | 81 | 20 | — → **1,060** | — → **26,720** |
| 61 | Mountain King | ground | — → **1,121,100** | — → **4,680,592** | — → **41** | — → **fort** | Extreme Mountain King | — → **7,769,800** | — → **41** | 480 | 86 | 20 | — → **1,114** | — → **27,834** |
| 62 | Blademaster | ground | — → **1,222,600** | — → **5,196,050** | — → **42** | — → **fort** | Extreme Blademaster | — → **8,533,100** | — → **42** | 480 | 86 | 20 | — → **1,118** | — → **28,952** |
| 63 | Summon | boss | — → **1,996,900** | — → **8,636,592** | — → **43** | — → **fort** | Summon | — → **14,030,800** | — → **43** | 450 | 201 | 25 | — → **2,272** | — → **31,224** |
| 64 | Green Dragon | air | — → **1,294,400** | — → **2,603,593** | — → **44** | — → **none** | Extreme Green Dragon | — → **2,992,500** | — → **44** | 380 | 91 | 20 | — → **1,176** | — → **32,400** |
| 65 | Arch Pit Lord | ground | — → **1,653,500** | — → **7,399,412** | — → **45** | — → **fort** | Extreme Arch Pit Lord | — → **11,765,500** | — → **45** | 480 | 101 | 25 | — → **1,280** | — → **33,680** |

## Combine recipes (v8.7 recipe books)

* **z Note**: Please note to create a special tower you need all the ingredients. You can make a special tower with your 5 placed gems or with your previous round gems. A "create special" button will appear and you will be notified if you have all the right gems. Kills from all its combined gems will be added to your Special Tower.
* **z Jade**: Damage: 30-35 Cooldown: 0.5 seconds Abilities: 50% slow poison over 2 seconds. Requires to Combine: Emerald Opal Flawed Sapphire
* **z Gold**: Damage: 160-190 Cooldown: 1 second Abilities: 25% chance to do 2x damage. -5 armor to enemies. Requires to Combine: Perfect Amethyst Flawless Amethyst Flawed Diamond
* **z Pink Diamond**: Damage: 250-275 Cooldown: 0.75 seconds Abilities: 10% chance to do 5x damage. Ground only. Requires to Combine: Perfect Diamond Topaz Diamond
* **z Yellow Sapphire**: Damage: 100 Cooldown: 1 second Abilities: 400 Splash damage with slows. Requires to Combine: Perfect Sapphire Flawless Topaz Flawless Ruby
* **z BloodStone**: Damage: 200 Cooldown: 1.5 seconds Abilities: Splash damage and 60 damage per second immolation. Requires to Combine: Perfect Ruby Flawless Aquamarine Amethyst
* **z Malachite**: Damage: 9 Cooldown: 0.5 seconds Abilities: Can attack 3 targets at 750 range. Requires to Combine: Chipped Opal Chipped Emerald Chipped Aquamarine
* **z Dark Emerald**: Damage: 90-140 Cooldown: 0.8 seconds Abilities: 10% chance to stun for 1.5 seconds. Requires to Combine: Perfect Emerald Flawless Sapphire Flawed Topaz
* **z Jade**: Damage: 30-35 Cooldown: 0.5 seconds Abilities: 50% slow poison over 2 seconds. Requires to Combine: Emerald Opal Flawed Sapphire
* **z Star Ruby**: Damage: 0 Cooldown: 0 second Abilities: 40 damage per second to enemies nearby. Requires to Combine: Chipped Amethyst Chipped Ruby Flawed Ruby
* **z Silver**: Damage: 20-25 Cooldown: 1 second Abilities: splash damage with slows. Requires to Combine: Chipped Sapphire Chipped Diamond Chipped Topaz
* **z Uranium**: Damage: 0 Cooldown: 0 second Abilities: 200 damage per second and 50% slows to units within 500 range. Requires to Combine: Perfect Topaz Flawed Opal Sapphire
* **z Red Crystal**: Damage: 50-75 Cooldown: 0.8 seconds Abilities: -4 armor aura to air units. Attacks air units only. Requires to Combine: Flawless Emerald Ruby Flawed Amethyst
* **z Elder Slate**: Damage: 200 Cooldown: 0.33 Seconds Abilities: 45% chance to cast spells: 200-400 damage, x1.45 per star (10 kills), up to 16,434 at 10 stars. Requires to Combine: Spell Slate Poison Slate
* **z Spell Slate**: Damage: 10-99 Cooldown: 0.5 seconds Abilities: 30% chance to cast random spells around 75 damage. Attacks ground and air. Requires to Combine: Aquamarine Flawed Diamond or Flawed Amethyst
* **z Poison Slate**: Damage: 50 Cooldown: 0.3 seconds Abilities: 50 poison damage every 2 seconds for 20 seconds. slows 25% Requires to Combine: Emerald Flawed Topaz or Flawed Opal or Flawed Aquamarine
* **z Opal Vein Slate**: Damage: 99 Cooldown: 0.5 seconds Abilities: 10% attack speed aura with 700 range. (stacks with opals) Requires to Combine: Opal Flawed Topaz or Flawed Ruby
* **z Wraith Slate**: Damage: 300 Cooldown: 0.3 Seconds Abilities: 10% attack speed aura. stacking flames: +350 damage per consecutive attack on a unit, x1.3 per star (10 kills), 4,825 at 10 stars. Requires to Combine: Slow Slate Opal Vein Slate
* **z Ancient Slate**: Damage: (its kills x 5-120)+(lvl x 50) Cooldown: 2.5 Seconds Abilities: Will hold a unit for 2.5 seconds dealing damage and reducing its armor by 12. Requires to Combine: Air Slate Hold Slate
* **z Hold Slate**: Damage: 160 + (its kills x 20) Cooldown: 2 Seconds Abilities: Any unit that walks over will be stunned for 1.5 seconds, 2 second cooldown. Requires to Combine: Topaz Flawed Amethyst or Flawed Sapphire
* **z Air Slate**: Damage: 40 Cooldown: 0.5 seconds Abilities: 850 range air attack. Requires to Combine: Amethyst Flawed Emerald or Flawed Opal or Flawed Ruby
* **z Slow Slate**: Damage: 100 Cooldown: 0.5 seconds Abilities: Permanent slows base move speed by 15% (not on damage tests.) Requires to Combine: Sapphire Flawed Diamond or Flawed Emerald or Flawed Aquamarine
* **z Damage Slate**: Damage: ([its kills x10] + [lvl x20]) Cooldown: 1 second Abilities: Attacks ground units only. 10% damage aura (250 a.o.e) Requires to Combine: Diamond Flawed Sapphire or Flawed Opal
* **z Viper Slate**: Damage: 160 Cooldown: 0.5 Seconds Abilities: 10% damage aura and 50 damage per second aura (400 a.o.e). Aura increase in damage per 10 kills. Attacks all tagets within 800 range. Requires to Combine: Range Slate Damage Slate
* **z Range Slate**: Damage: 60 Cooldown: 0.5 seconds Abilities: Attacks all targets within 600 range. Requires to Combine: Ruby Flawed Topaz or Flawed Amethyst or Flawed Ruby
