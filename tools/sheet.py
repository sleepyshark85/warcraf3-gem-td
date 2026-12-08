"""Writes REBALANCE.md from the values rebalance.py computed and applied."""
import os

ORDER = ['T1 Chipped', 'T1 Flawed', 'T1 Normal', 'T2 Flawless', 'T2 Perfect', 'T3 Special', 'T4 Great',
         'T5 Yellow (top)', 'T6 Red (god)', 'Slate']


def n(v):
    return f'{v:,.0f}' if isinstance(v, (int, float)) else (v or '—')


def arrow(a, b):
    return n(a) if a == b else f'{n(a)} → **{n(b)}**'


def write(g):
    T, W = g['tower_rows'], g['wave_rows']
    md = []
    md.append(f"# Gem TD {g['VERSION']}: rebalance sheet\n")
    md.append(f"Patched map: `{os.path.basename(g['OUTMAP'])}` (same folder). The original map is untouched. "
              "Every number below is what the patched map actually contains. To change a rule, edit the settings at the top of `rebalance.py` and rebuild.\n")

    md.append("## The rules\n")
    eb = g['END_BONUS']
    md.append(f"""| Area | Before | After |
|---|---|---|
| Gold after each wave | 5 + 2 × wave | {eb[0]} + {eb[1]} × wave |
| Total income, waves 1–50 (bounty + wave bonus) | {n(g['cum_old'])} | {n(g['cum_new'])} |
| Upgrade prices | up to 12,000 per step | ×{g['PRICE_SCALE']:.3f} of the reference price list (Great gems {g['new_cost']['h031']}, GOD Shadow {g['new_cost']['h04Y']}, Atomic {g['new_cost']['h04Z']}). The scale is the gold left for towers at wave 50 divided by {n(g['REF_TOWER_GOLD'])}, the gold the planned full board costs at reference prices, so the same board is affordable by wave 50 |
| Tower damage for gold-bought towers | free-form, up to 360k DPS | target effective DPS = {g['DPS_BASE']} + {g['DPS_PER_GOLD']} × total *reference* gold on its upgrade path (cheaper prices don't make towers weaker); ×{g['SUPPORT_FACTOR']} for towers that give a damage aura. Towers reachable for ≤ {g['CHEAP_PATH']} gold keep their damage unless they exceed 1.5× target |
| Critical strike | up to 66% chance, up to ×500 | max {g['CRIT_CAP_CHANCE']:g}% chance, max ×{g['CRIT_CAP_MULT']:g}. Kill-scaled crits (Ancient Blood Stone) keep their progression, squeezed into ×2–×{g['CRIT_CAP_MULT']:g} |
| Damage auras (per ability) | +20% to +600%, several per tower | capped by tower cost: +20% (cheap), +25% (< 2,000 gold path), +35% (< 4,000), +50% (top). One damage aura per tower, except the Aura tower line. Viper Slate's kill-scaled aura: +5% → +50% (was +20% → +200%) |
| Creep HP, waves 1–{g['CALIB_FROM']-1} | — | unchanged |
| Creep HP, waves {g['CALIB_FROM']}–50 | jumps up to 7× between waves, 1.1M at the end | derived from the board model below. Extreme: a full board needs {g['T_START']:g} s of fire at wave {g['CALIB_FROM']-1} rising to {g['T_END']:g} s at wave 50. Normal: {g['NORMAL_SHARE']*100:g}% of that. Bosses ×2.5 (wave {g['CALIB_FROM']}) → ×1.5 (wave 50). Up to wave {g['ORIG_FLOOR_TO']} no creep has less HP than in the original. Wave 50: {n(W[49]['new_hp'])} HP Normal, {n(W[49]['ext_new_hp'])} HP Extreme |
| Extreme air waves | same air creep as Normal | each air wave from 17 on has its own Extreme copy (added to the Extreme wave table), so the two modes are tuned separately |
| Creep armor, waves 31–50 | up to 350 (blocks 95.5%) | 3 at wave 30 rising to 30 at wave 50 (blocks ~63%), air included |
| Divine armor (waves 49–50) | takes 0.75× from everything | changed to fortified |
| Hidden HP on waves 48–50 | Phoenix +300k, wave 49–50 creeps +600k from item "life bonus" abilities (3–6 × 99,999) | removed; the HP column is the real HP. "Before" HP in the wave table includes the hidden bonus |
| Slates | flat damage; Elder spells only ×2 at 10 stars, Wraith flames fixed | Elder spells ×{g['ELDER_STAR_GROWTH']:g} per star, Wraith flames ×{g['WRAITH_STAR_GROWTH']:g} per star (table below). No % max-HP burn |
| Boss COVID (damage test after the last wave) | {g['covid_old']/1e9:.2f} billion HP, after wave 50 | {g['covid_new']/1e6:,.0f} million HP after wave {g['LAST_WAVE']} ({g['COVID_LAST_MULT']:g}× the fire the whole last Extreme wave takes). Classic Mode uses the same boss, also after wave {g['LAST_WAVE']} (Classic Mode used to end at 42) |
| Classic Mode damage tests | {', '.join(f'{n} after wave {w}: {o:,} HP' for n, w, o, h in g['classic_tests'].values())}, divine | {', '.join(f'{n}: {h:,} HP' for n, w, o, h in g['classic_tests'].values())} ({g['CLASSIC_TEST_MULT']:g}× the fire the whole Extreme wave before it takes), fortified |
| Waves 51–{g['LAST_WAVE']} | — | new: {', '.join(f"{w} {v[0]}" for w, v in g['NEW_WAVES'].items())}. HP from the same board model, target fire time +{(g['POST_SECS_GROWTH']-1)*100:g}% per wave after 50, armor +1 per wave |
| Extreme late ramp | — | Extreme HP ×1 at wave {g['LATE_FROM']} → ×{1+g['LATE_UP']:g} at wave {g['LATE_TO']} and after, on top of ×{g['EXT_HP_MULT']:g} |
""")

    md.append("## How the difficulty is set\n")
    w50 = W[49]; P = g['PARTIAL']
    md.append(f"""Creep HP from wave {g['CALIB_FROM']} on comes from a model of what a player's towers can do, not from a hand-made curve.

* **Full board**: {g['SPEND']*100:g}% of the gold left after Gem Quality and Extra Chances (next section) turned into upgraded towers at {g['DPS_PER_GOLD']/g['PRICE_SCALE']:.1f} DPS per gold actually paid, every damage-aura group (+{g['AURA_FULL']*100:g}% on average by wave 50), −{g['SHRED_FULL']} armor from shred towers, and the combined slates (Elder/Wraith star spells, holds, Viper aura) taking ~{g['SLATE_FULL']*100:g}% of each creep's HP. All of it ramps up as income comes in.
* **Setup bonus from Extra Chances**: picking the exact Perfect gems your recipes need makes a full setup more reliable, so the full board is assumed up to +{g['CHANCE_BONUS']*100:g}% stronger, growing with the chosen Perfect gems collected so far (0 before chancing starts, full at wave 50). Creep HP rises with it, so late waves are about {g['CHANCE_BONUS']*100:g}% harder than without this.
* **Partial board** ("most but not all"): {P['spend']*100:g}% of the gold, half the auras, a third of the armor shred, no combined slates, half the setup bonus.
* The table below shows, for each wave, **seconds of non-stop fire** each board needs to kill all 10 creeps.

| Wave 50 | Full board | Partial board |
|---|--:|--:|
| Extreme | **{w50['secs_ext_full']:g} s** | {w50['secs_ext_partial']:g} s |
| Normal | {w50['secs_normal_full']:g} s | {w50['secs_normal_partial']:g} s |

The intent: on Extreme only a full board keeps up, and a partial board needs about 4× longer. A partial board on Normal is about as hard as a full board on Extreme.

**How to tune after playtesting.** The model can't know how long creeps actually spend in range of your towers in a real maze. That's the one number to calibrate:
* If Extreme wave 50 is still beatable without a full board, raise `T_END`. If a full board can't beat it, lower it.
* If Normal is too hard or too easy, change `NORMAL_SHARE`.
* Boss strength comes from `boss_mult`.
""")
    S = g['sinks']; cb = g['cum_before']
    qmax = next(w for w in S if S[w]['quality'] == len(g['QUALITY_LEVELS']))
    rmax = next((w for w in S if S[w]['research'] == len(g['RESEARCH_LEVELS'])), None)
    rounds = [w for w in S if S[w]['chance']]
    exp_gems = sum(5 * S[w]['p_gem'] for w in rounds); hit_rounds = sum(S[w]['p_round'] for w in rounds)
    md.append(f"""## Gold sinks: Gem Quality and Extra Chances

The model assumes you buy these before towers, every game:

* **Increase Gem Quality** (8 levels, {'/'.join(str(x) for x in g['QUALITY_LEVELS'])} gold = {sum(g['QUALITY_LEVELS']):,}). Maxed, each gem is 30% Flawed / 30% Normal / 30% Flawless / 10% Perfect. Bought as soon as affordable: **maxed at wave {qmax}**.
* **Increase Extra Chances** (5 levels, unlocked at max quality, ~{sum(g['RESEARCH_LEVELS']):,} gold assuming the stock +25 per level). Done by **wave {rmax}**.
* **Extra Chance** ({g['EXTRA_CHANCE']} gold, once per round) **every round** from wave {qmax}: {len(rounds)} rounds, {len(rounds)*g['EXTRA_CHANCE']:,} gold.

From the script: with Extra Chance on, each of the 5 gems rolls 1 to (83 + research level), and anything above 80 is your chosen Perfect gem. That's **3/83 = 3.6% per gem** at research 0 and **8/88 = 9.1%** fully researched, so **{100*(1-(80/88)**5):.0f}% per round** to get at least one. Over the game that's about **{exp_gems:.0f} chosen Perfect gems**, landing in about {hit_rounds:.0f} of the {len(rounds)} rounds.

| Wave | Income so far | Gem Quality + Extra Chances so far | Left for towers |
|--:|--:|--:|--:|
""" + '\n'.join(f"| {w} | {n(cb[w])} | {n(S[w]['sink_total'])} ({100*S[w]['sink_total']/cb[w]:.0f}%) | {n(S[w]['tower_gold'])} |"
                for w in (10, 15, 20, 25, 30, 35, 40, 45, 50)) + f"""

Income stays low ({g['END_BONUS'][0]} + {g['END_BONUS'][1]} × wave after each wave), so after paying for all of this only about {n(S[50]['tower_gold'])} gold goes into towers by wave 50. Upgrade prices are scaled down to match, which keeps the board affordable, but mostly in the last 10–15 waves: high-level towers come late. Until about wave 30, Extra Chance takes most of each round's gold. Creep HP up to wave {g['ORIG_FLOOR_TO']} never drops below the original anyway.
""")
    top = sorted([r for r in T if r['new_eff_dps']], key=lambda r: -r['new_eff_dps'])[:3]
    md.append("Strongest single towers now: " + ', '.join(f"{r['name']} {n(r['new_eff_dps'])} DPS" for r in top) +
              f". Value per gold is flat across tiers: about {g['DPS_PER_GOLD']/g['PRICE_SCALE']*1000:,.0f} effective DPS per 1,000 gold for damage towers "
              f"and about {g['DPS_PER_GOLD']*g['SUPPORT_FACTOR']/g['PRICE_SCALE']*1000:,.0f} for aura towers, so a wide board of many high-level towers beats saving for one.\n")

    md.append("## Towers\n")
    md.append("Only towers with a change are listed. Basic gems and free recipe towers are unchanged. "
              "*Path* = total upgrade gold to reach the tower. *DPS* = average damage ÷ cooldown × expected crit, single target, before armor.\n")
    for t in ORDER:
        rows = [r for r in T if r['tier'] == t and (r['old_cost'] != r['new_cost'] or r['old_avg_dmg'] != r['new_avg_dmg']
                                                     or r['old_crit'] != r['new_crit'] or r['old_aura'] != r['new_aura'])]
        if not rows:
            continue
        rows.sort(key=lambda r: r['new_path'])
        md.append(f"### {t}\n")
        md.append("| Tower | Upgrade price | Path | Avg damage | CD | Crit | DPS | Damage aura | DPS per 1k gold |")
        md.append("|---|--:|--:|--:|--:|---|--:|---|--:|")
        for r in rows:
            crit = r['old_crit'] if r['old_crit'] == r['new_crit'] else f"{r['old_crit']} → **{r['new_crit']}**"
            aura = r['old_aura'] if r['old_aura'] == r['new_aura'] else f"{r['old_aura']} → **{r['new_aura']}**"
            md.append(f"| {r['name']} | {arrow(r['old_cost'], r['new_cost'])} | {arrow(r['old_path'], r['new_path'])} | "
                      f"{arrow(r['old_avg_dmg'], r['new_avg_dmg'])} | {r['cd']} | {crit or '—'} | "
                      f"{arrow(r['old_eff_dps'], r['new_eff_dps'])} | {aura or '—'} | {n(r['dps_per_1k'])} |")
        md.append("")

    md.append("## Slates\n")
    md.append("No % max-HP burn (v8.4 had one). Basic slates work as in v7.9. Combined slates scale with their **stars** "
              "(1 star per 10 kills, 10 stars max): Elder Slate spell damage and Wraith Slate flames grow per star, Viper Slate's damage aura grows with kills, "
              "Ancient Slate holds and shreds armor as before.\n")
    md.append("| Stars | " + " | ".join(name for name, _ in g['ELDER_SPELLS'].values()) + " | Wraith flames per stack | Wraith explosion |")
    md.append("|--:|" + "--:|" * (len(g['ELDER_SPELLS']) + 2))
    for l in (1, 3, 5, 8, 11):
        md.append(f"| {l - 1} | " + " | ".join(f"{g['elder_dmg'](c, l):,}" for c in g['ELDER_SPELLS']) +
                  f" | {int(g['AB']['A02V'].get('Nic1', l)):,} | {int(g['AB']['A02V'].get('Nic2', l)):,} |")
    md.append("")

    md.append("## Waves\n")
    md.append("*HP* is the Normal creep; *Extreme HP* is the creep Extreme mode spawns instead (from wave 17). "
              "Armor is before the difficulty aura (Normal −2, Hard +8, Extreme +12). "
              "*Secs* = seconds of non-stop fire the modelled board needs for the whole wave (see above). It shows the shape of the difficulty, not a promise.\n")
    md.append("| Wave | Creep | Kind | HP (Normal) | Extreme HP | Armor | Armor type | Extreme: full / partial secs | Normal: full / partial secs | Gold after wave | Total gold so far |")
    md.append("|--:|---|---|--:|--:|--:|---|--:|--:|--:|--:|")
    for r in W:
        w = r['wave']
        at = r['old_type'] if r['old_type'] == r['new_type'] else f"{r['old_type']} → **{r['new_type']}**"
        md.append(f"| {w} | {r['creep']} | {r['kind']} | {arrow(r['old_hp'], r['new_hp'])} | "
                  f"{arrow(r['ext_old_hp'], r['ext_new_hp']) if r['ext_old_hp'] != '' else '—'} | {arrow(r['old_armor'], r['new_armor'])} | {at} | "
                  f"{r['secs_ext_full']:g} / {r['secs_ext_partial']:g} | {r['secs_normal_full']:g} / {r['secs_normal_partial']:g} | "
                  f"{arrow(r['old_wave_gold'], r['new_wave_gold'])} | {arrow(r['old_cum_gold'], r['new_cum_gold'])} |")
    md.append("")

    md.append("## Not changed\n")
    md.append("* Basic gems (Chipped → Perfect) and free recipe towers. Their damage is unchanged, but auras and armor reduction still help them late.\n"
              "* Trigger-based on-hit effects (gold procs, lightning, frost nova, stuns, the Damage/Hold/Ancient slate script damage). Slates get the new % damage on top.\n"
              "* Creep bounty, lives lost per leak, speed, waves 1–30, the post-wave-50 damage test, the slot machine and blackjack.\n"
              "* Tooltips: crit, aura and damage numbers in the changed towers' and abilities' text were rewritten to the new values, and changed towers get a blue *[Rebalanced]* line with their new average damage and DPS. The rest of the text is original.\n")

    md.append("## Playtest checklist\n")
    md.append("1. The map loads and wave 1 starts (this confirms the script edit compiles).\n"
              "2. Place a slate, watch a creep's HP drop about once per second while it's in range.\n"
              f"3. Wave bonus: the gold after wave 1 should be {g['END_BONUS'][0] + g['END_BONUS'][1]} ({g['END_BONUS'][0]} + {g['END_BONUS'][1]}).\n"
              "4. Check a Great gem upgrade costs 800 and GOD Shadow 2,200.\n"
              "5. On Extreme, wave 20 should spawn \"Extreme Tamed Bird\" (the new Extreme air creeps).\n"
              "6. Play Extreme to wave 50 with a full board, then without one. Tune `T_END` (Extreme) and `NORMAL_SHARE` (Normal) in `rebalance.py` and rebuild.\n")
    open(os.path.join(g['OUTDIR'], 'REBALANCE.md'), 'w', encoding='utf-8').write('\n'.join(md))
