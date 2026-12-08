"""Gem TD v7.9 rebalance: computes new numbers, writes the sheet, builds the patched map."""
import re, csv, os, math, collections
from objrw import ObjFile
import mpq, mpqpatch

HERE = os.path.dirname(os.path.abspath(__file__))
OUTDIR = os.path.dirname(HERE)          # the GemTD folder (this script lives in GemTD/tools)
SRC = os.path.join(OUTDIR, "[BK's] Gem TD v7.9.w3x")
OLD_VERSION, VERSION = 'v7.9', 'v8.7'
OUTMAP = os.path.join(OUTDIR, f"[BK's] Gem TD {VERSION}.w3x")

# ============================== knobs ==============================
END_BONUS = (10, 4)                 # gold after each wave = a + b * wave   (was 5 + 2 * wave)
# Reference upgrade prices, keyed by tower id (only towers whose old price was > 500 differ from v7.9).
# Tower damage is set from these. The price players actually pay is reference x PRICE_SCALE, where
# PRICE_SCALE = gold left for towers at wave 50 / REF_TOWER_GOLD (the gold that buys the planned
# full board at reference prices), so the same board is affordable by wave 50 whatever the income.
REF_TOWER_GOLD = 28490
PRICE_UP = 1.5                      # expensive upgrades cost 1.5x the scaled price (upgrades felt too cheap)
CHEAP_PRICE_KEEP = 500              # upgrades that cost <= this in v7.9 keep their v7.9 price
NEW_COST = {
    # Great gems and other 1,000-gold steps
    'h031': 800, 'h032': 800, 'h02Y': 800, 'h02Z': 800, 'e005': 800, 'h02X': 800, 'h03W': 800, 'h030': 800,
    'h04A': 800, 'h059': 800, 'h056': 800, 'h04V': 800,
    'h04T': 1200, 'h05D': 1200,                                  # Extreme, Egyptian Diamond (2,000)
    'h052': 1000, 'h04X': 1000, 'h053': 1000,                    # Ultimate Sapphire I-III (3,000, long chain)
    'h054': 1200, 'h055': 1200, 'h057': 1200,                    # Ultimate Sapphire IV, V, MAX (6,000, long chain)
    'n00H': 1600, 'h04W': 1600,                                  # Professional King, Legend (4,000)
    'hatw': 2000, 'h050': 2000, 'h051': 2000,                    # Aura line (5,000)
    'h04Y': 2500, 'h05E': 2500,                                  # GOD Shadow (6,000), Bloody Orb (5,000): final-step price like the other finals
    'h058': 2400, 'h05B': 2400,                                  # Galaxy, Universe (7,000)
    'h05A': 2500, 'h05G': 2500, 'h05C': 2500, 'h05F': 2500,      # Master Opal, Serendibite, Secret gem, Hero Opal (8,000)
    'h04S': 2800,                                                # Infinity Stone (10,000)
    'h04Z': 3000,                                                # Atomic (12,000)
}
DPS_BASE, DPS_PER_GOLD = 100, 2.5   # target effective DPS = base + per_gold * total upgrade gold on the path
SUPPORT_FACTOR = 0.6                # towers that give a damage aura hit for 60% of the target
CHEAP_PATH = 500                    # towers reachable for <= this much gold keep their damage unless > 1.5x target
CRIT_CAP_CHANCE, CRIT_CAP_MULT = 30.0, 5.0
def aura_cap(path):                 # max damage-aura bonus per ability, by path gold of the strongest user
    return 0.20 if path < 500 else 0.25 if path < 2000 else 0.35 if path < 4000 else 0.50
VIPER_AURA_SCALE = 0.25             # Viper Slate kill-scaled aura: +20%..+200%  ->  +5%..+50%

# creeps: HP is derived from what a "full board" can do on Extreme.
# Full board = all income spent on high-level towers, every damage-aura group, armor shred and the
# 4 combined slates. Waves 1..CALIB_FROM-1 keep their original HP.
CALIB_FROM = 15
SPEND = 0.9                         # share of income that ends up in towers
MIX = 0.9                           # damage / support tower mix (support towers hit for 60%)
AURA_FULL = 1.5                     # full board at wave 50: +150% average from the 5 damage-aura groups
SHRED_FULL = 18                     # full board at wave 50: -18 armor (Paraiba/Amethyst/Aura/Desolate)
SLATE_FULL = 0.24                   # combined slates (Elder/Wraith star spells, holds, Viper) take ~24% of each creep's HP
EXT_ARMOR = 12                      # Extreme setting aura on creeps
T_START, T_END = 3.5, 150.0         # seconds of non-stop full-board fire per wave on Extreme:
POST_SECS_GROWTH = 1.06             # waves 51+: +6% more fire needed per wave on top of the board's growth
def target_secs(w):                 # ~3.5 s (what the original waves 10-14 take) growing to T_END at wave 50
    if w > 50:
        return T_END * POST_SECS_GROWTH ** (w - 50)
    k = (w - (CALIB_FROM - 1)) / (50 - (CALIB_FROM - 1))
    return T_START * (T_END / T_START) ** k
PARTIAL = dict(spend=0.65, aura=0.5, shred=0.33, slate=0.08, chance=0.5)   # "most but not all": shown for comparison
NORMAL_SHARE = 0.3                  # Normal creeps: 30% of the Extreme target, so a 'partial' board on Normal
                                    # is about as hard as a full board on Extreme
SHARED_SHARE = 0.45                 # waves 15-16 (before Extreme creeps start): between Normal and Extreme
AIR_COVER = 0.85                    # share of the board that can shoot air
ORIG_FLOOR_TO = 30                  # up to this wave a creep never gets less HP than in the original map
EXT_MID_MULT = 1.5                  # ...and an Extreme creep never less than 1.5x its original HP
EXT_HP_MULT = 1.875                 # every Extreme creep (waves 17+): x1.5 (playtest: still easy), then +25% more
LATE_FROM, LATE_TO, LATE_UP = 30, 50, 0.3   # Extreme late ramp: x1 at wave 30 -> x1.3 at wave 50 and after (playtest: 35+ easy)
def late_mult(w):
    return 1 + LATE_UP * min(1.0, max(0.0, (w - LATE_FROM) / (LATE_TO - LATE_FROM)))
EXT_NERF, EXT_NERF_WAVES = 0.9, lambda w: w == 20 or w >= 48   # playtest: Extreme air wave 20 and waves 48+ too hard
def ext_nerf(w):
    return EXT_NERF if EXT_NERF_WAVES(w) else 1.0
EXT_GROUND_UP, EXT_GROUND_SKIP = 1.3, {21}   # playtest: Extreme ground waves too easy with a maze (wave 21 boss is hard enough)
def ext_ground(w, air):
    return 1.0 if air or w in EXT_GROUND_SKIP else EXT_GROUND_UP
# late Extreme air: flyers skip the maze and normal attacks do 0.2x to them; playtest: barely past 52, stuck at 56
EXT_AIR_LATE = {52: 0.8, 56: 0.5, 60: 0.6, 64: 0.5}   # on top of EXT_NERF
AIR_AFTER_UNIVERSE = 0.85          # Extreme air waves 48+: Universe (1.5x vs air) lost most of its damage
EXT_HP_SET = {32: 32000}           # Extreme air wave 32 fell to half of wave 24 (24 is held up by the original-HP floor)
def armor_at(w):                    # waves > 30: 3 at wave 30 -> 30 at wave 50, then +1 per wave
    return 3 + round((w - 30) * 1.35) if w <= 50 else 30 + (w - 50)
AIR_ARMOR = 1.0                     # air waves: same armor as ground
def boss_mult(w):                   # 'Summon' waves: x2.5 of the wave target at wave 15 -> x1.5 at wave 50 and after
    return max(1.5, 2.5 - (w - CALIB_FROM) / (50 - CALIB_FROM))
REPLACE_ARMOR_TYPE = {'divine': 'fort'}
COVID_LAST_MULT = 3.2               # damage test boss after the last wave: 3.2x the fire the whole last Extreme wave takes
                                    # (v7.9: ~2.0 billion HP; v8.3: 3.2x wave 50 = 40M, "killed pretty easy")

# waves 51..LAST_WAVE (new in v8.4): normal-mode creep, Extreme creep is an 'Extreme' copy.
# Air every 4th wave and 'Summon' bosses every 7th wave, as in waves 1-50. HP comes from the board model.
LAST_WAVE = 65
NEW_WAVES = {   # wave: (name, kind, model, scale, bounty, lives lost on leak)
    51: ('Doom Guard', 'ground', 'units\\demon\\DoomGuard\\DoomGuard.mdl', 1.3, 60, 20),
    52: ('Frost Wyrm', 'air', 'units\\undead\\FrostWyrm\\FrostWyrm.mdl', 0.8, 60, 20),
    53: ('Mountain Giant', 'ground', 'units\\nightelf\\MountainGiant\\MountainGiant.mdl', 1.0, 65, 20),
    54: ('Crypt Lord', 'ground', 'units\\undead\\HeroCryptLord\\HeroCryptLord.mdl', 1.3, 65, 20),
    55: ('Dread Lord', 'ground', 'units\\undead\\HeroDreadLord\\HeroDreadLord.mdl', 1.4, 70, 20),
    56: ('Summon Azure Dragon', 'boss air', 'units\\creeps\\AzureDragon\\AzureDragon.mdl', 1.2, 150, 25),
    57: ('Lich King', 'ground', 'units\\undead\\HeroLich\\HeroLich.mdl', 1.4, 75, 20),
    58: ('Demon Hunter', 'ground', 'units\\nightelf\\HeroDemonHunter\\HeroDemonHunter.mdl', 1.4, 75, 20),
    59: ('Fallen Paladin', 'ground', 'units\\human\\HeroPaladin\\HeroPaladin.mdl', 1.4, 80, 20),
    60: ('Chimaera', 'air', 'units\\nightelf\\Chimaera\\Chimaera.mdl', 1.0, 80, 20),
    61: ('Mountain King', 'ground', 'units\\human\\HeroMountainKing\\HeroMountainKing.mdl', 1.5, 85, 20),
    62: ('Blademaster', 'ground', 'units\\orc\\HeroBladeMaster\\HeroBladeMaster.mdl', 1.5, 85, 20),
    63: ('Summon', 'boss', 'units\\demon\\Infernal\\Infernal.mdl', 1.5, 200, 25),
    64: ('Green Dragon', 'air', 'units\\creeps\\GreenDragon\\GreenDragon.mdl', 1.0, 90, 20),
    65: ('Arch Pit Lord', 'ground', 'units\\demon\\HeroPitLord\\HeroPitLord.mdl', 2.0, 100, 25),
}
assert sorted(NEW_WAVES) == list(range(51, LAST_WAVE + 1))

# gold sinks the player pays before towers: bought as soon as affordable, in this order
START_GOLD = 10
QUALITY_LEVELS = [20 + 30 * k for k in range(8)]       # 'Increase Gem Quality' R000: 20, 50, ... 230
RESEARCH_LEVELS = [50 + 25 * k for k in range(5)]      # 'Increase Extra Chances' R001: 50 + stock +25/level
EXTRA_CHANCE = 175                                     # one Extra Chance per round, every round after quality is maxed
CHANCE_BONUS = 0.15                 # Extra Chances make recipes reliable, so a full setup is ~15% stronger by wave 50;
                                    # grows with the chosen Perfect gems collected so far (creep HP follows)

# slates: no % max-HP burn (v8.4 had one; playtest: 1-2 good slates trivialised waves 35+).
# Combined slates scale with their stars instead (1 star = 10 kills, max 10 stars = ability level 11):
# Elder Slate spells: damage x ELDER_STAR_GROWTH per star (v7.9: +10% of level 1 per star, x2 at 10 stars)
ELDER_STAR_GROWTH = 1.45            # x41 at 10 stars: Thunder Clap 300 -> ~12,000 (1.6 risked an early Elder snowballing)
ELDER_SPELLS = {'A05Z': ('Fan of Knives', ['Efk1']), 'A05X': ('Thunder Clap', ['Htc1']), 'A05Y': ('Poison Shot', ['Esh5', 'Esh1']),
                'A060': ('Frost Nova', ['Ufn1', 'Ufn2']), 'A062': ('Shockwave', ['Osh1']), 'A063': ('Forked Lightning', ['Ocl1'])}
ELDER_CAPS = {'A05Z': ('Efk2', 'Efk1', 10), 'A062': ('Osh2', 'Osh1', 10)}   # max-damage fields: 10 targets' worth
# Wraith Slate Incinerate (A02V, 1 level in v7.9): 11 levels set from its stars by the kill trigger.
# Incinerate stacks (+350, +700, +1050 ... per attack), so it grows slower than Elder's spells.
WRAITH_STAR_GROWTH = 1.3            # x14 at 10 stars: 350 -> ~4,800 per stack
SLATE_EXCLUDE = ['H036', 'H04B', 'h04Q', 'h02S', 'h02T']   # damage-test boss / dummies / minigame units
# ===================================================================

m = mpq.MPQ(SRC)
raw_j = m.read('war3map.j'); raw_u = m.read('war3map.w3u'); raw_a = m.read('war3map.w3a')
misc = m.read('war3mapMisc.txt').decode('latin1')
U = ObjFile(raw_u, False); A = ObjFile(raw_a, True)
UN = U.by_id(); AB = A.by_id()

def clean(s):
    s = re.sub(r'\|c[0-9a-fA-F]{8}', '', str(s or '')).replace('|r', '').replace('|n', ' ')
    return re.sub(r'\s+', ' ', s).strip()

BASE = {'hgtw': dict(cd=0.9, dice=1, sides=5), 'hctw': dict(cd=2.5, dice=1, sides=25),
        'ensh': dict(cd=1.0, dice=1, sides=2), 'ncop': dict(cd=1.0, dice=1, sides=1),
        'hatw': dict(cd=1.0, dice=1, sides=1)}
CREEP_BASE = dict(udef=2, udty='heavy')

# ---------------- economy first: the gold left for towers sets the prices ----------------
def read_xv(first):
    ls = re.sub(r'[\r\n]+', '\n', raw_j.decode('latin1')).split('\n')
    i = next(k for k, l in enumerate(ls) if l.startswith(first)); w = {}
    for l in ls[i:i + 60]:
        mm = re.match(r"set Xv\[(\$?[0-9A-Fa-f]+)\]='(\w{4})'", l)
        if mm:
            k = mm.group(1); w[int(k[1:], 16) if k.startswith('$') else int(k)] = mm.group(2)
    return w

def bounty(uid):
    o = UN[uid]
    return o.get('ubba', 0, 0) + o.get('ubdi', 0, 0) * (o.get('ubsi', 0, 0) + 1) / 2

_wave_unit = read_xv("set Xv[1]='h00D'")
NEW_BOUNTY_DICE = 1                 # new waves copy wave 50's bounty dice (base + 1d1)
def wave_bounty(w):
    return NEW_WAVES[w][4] + NEW_BOUNTY_DICE if w > 50 else bounty(_wave_unit[w])
WAVES = range(1, LAST_WAVE + 1)
gold_new_w = {w: wave_bounty(w) * 10 + END_BONUS[0] + END_BONUS[1] * w for w in WAVES}
cum_before = {w: START_GOLD + sum(gold_new_w[k] for k in range(1, w)) for w in WAVES}

def simulate_sinks():
    """Round by round: max Gem Quality first, then Extra Chances research, then an Extra Chance
    every round once quality is maxed. Returns per-wave rows; what is left goes to towers."""
    q = list(QUALITY_LEVELS); r = list(RESEARCH_LEVELS)
    bank = START_GOLD; spent = 0; rows = {}
    for w in WAVES:
        if w > 1:
            bank += gold_new_w[w - 1]
        paid = 0; chance = False
        while q and bank >= q[0]:
            bank -= q[0]; paid += q.pop(0)
        if not q:
            while r and bank >= r[0] + EXTRA_CHANCE:
                bank -= r[0]; paid += r.pop(0)
            if bank >= EXTRA_CHANCE:
                bank -= EXTRA_CHANCE; paid += EXTRA_CHANCE; chance = True
        spent += paid
        level = len(RESEARCH_LEVELS) - len(r)
        p = (3 + level) / (83 + level)
        rows[w] = dict(quality=len(QUALITY_LEVELS) - len(q), research=level, chance=chance,
                       p_gem=p, p_round=1 - (1 - p) ** 5 if chance else 0.0,
                       sink_paid=paid, sink_total=spent, tower_gold=cum_before[w] - spent)
    return rows

sinks = simulate_sinks()
tower_gold = {w: sinks[w]['tower_gold'] for w in sinks}
PRICE_SCALE = tower_gold[50] / REF_TOWER_GOLD

def price(ref, orig):
    if not ref:
        return 0
    if orig <= CHEAP_PRICE_KEEP:        # early specials (Fire Star, Star, Silver Knight...) keep v7.9 prices
        return orig
    return max(5, 5 * round(ref * PRICE_SCALE * PRICE_UP / 5))

# ---------------- towers: graph and paths ----------------
TOWER_BASES = ('hgtw', 'hctw', 'ensh', 'ncop', 'hatw')
SKIP = {'h006', 'h00F', 'h00G', 'h04R', 'n006', 'n007', 'n00B', 'n00D', 'h04U'}
towers = [o for o in U.all() if o.orig in TOWER_BASES and o.id not in SKIP]
# Bloody Sovereign's Orb becomes the hero-attack final (no other final has hero attack); it no longer
# upgrades to GOD Shadow, which is still built from Professional King
U.by_id()['h05E'].mods = [mm for mm in U.by_id()['h05E'].mods if mm[0] != 'uupt']
parents = collections.defaultdict(list)
for o in U.all():
    for t in str(o.get('uupt', 0, '') or '').split(','):
        if t and o.id != 'h04U':
            parents[t].append(o.id)

old_cost = {o.id: o.get('ugol', 0, 0) or 0 for o in towers}
ref_cost = {k: NEW_COST.get(k, v) for k, v in old_cost.items()}      # sets tower power
new_cost = {k: price(v, old_cost[k]) for k, v in ref_cost.items()}   # what players pay

def path(tid, cost, seen=()):
    own = cost.get(tid, 0)
    ps = [p for p in parents.get(tid, []) if p in cost and p not in seen]
    return own + (min(path(p, cost, seen + (tid,)) for p in ps) if ps else 0)

def tier(o):
    n = str(o.get('unam', 0, '')); raw = clean(n)
    if raw == 'Infinity Stone': return 'T6 Red (god)'
    if '|cffff0000' in n: return 'T6 Red (god)'
    if '|cffffff00' in n or raw in ('Aura', 'Aura level 2', 'Aura Max', 'Stone of Life'): return 'T5 Yellow (top)'
    if '|cffff3300' in n: return 'T4 Great'
    if o.orig == 'ncop': return 'Slate'
    if '|cff33ff33' in n: return 'T3 Special'
    for p, t in (('Chipped', 'T1 Chipped'), ('Flawed', 'T1 Flawed'), ('Flawless', 'T2 Flawless'), ('Perfect', 'T2 Perfect')):
        if raw.startswith(p): return t
    return 'T1 Normal'

def abilities(o):
    return [c for c in str(o.get('uabi', 0, '') or '').split(',') if c in AB]

# ---------------- crit + aura abilities ----------------
def levels(a):
    return sorted({mm[2] for mm in a.mods if mm[2] > 0}) or [1]

def crit_of(a, lvl=1):
    p = a.get('Ocr1', lvl, a.get('Ocr1', 1, 15.0)); mult = a.get('Ocr2', lvl, a.get('Ocr2', 1, 2.0))
    return p, mult

def is_dummy_crit(a):
    p, mult = crit_of(a)
    return p >= 100 and mult <= 1.0

orig_abil = {o.id: abilities(o) for o in towers}
users = collections.defaultdict(list)
for o in towers:
    for c in abilities(o):
        users[c].append(o.id)

old_crit, new_crit, crit_text = {}, {}, {}
for code, a in AB.items():
    if a.orig not in ('ACct', 'AOcr') or is_dummy_crit(a):
        continue
    lv = levels(a)
    old_crit[code] = crit_of(a)
    ms = [crit_of(a, l)[1] for l in lv]
    for l in lv:
        p, mult = crit_of(a, l)
        np_ = min(p, CRIT_CAP_CHANCE)
        if len(set(ms)) > 1:     # kill-scaled crit: keep the progression, squeezed into 2..cap
            nm = 2 + (mult - min(ms)) / (max(ms) - min(ms)) * (CRIT_CAP_MULT - 2)
        else:
            nm = min(mult, CRIT_CAP_MULT)
        if (np_, nm) != (p, mult):
            a.set('Ocr1', float(np_), l, 2, 1); a.set('Ocr2', float(round(nm, 2)), l, 2, 2)
    new_crit[code] = crit_of(a)

old_aura, new_aura = {}, {}
for code, a in AB.items():
    if a.orig not in ('ACac', 'AOac'):
        continue
    vals = [a.get('Cac1', l) for l in levels(a) if a.get('Cac1', l) is not None]
    if not vals:
        continue
    v = vals[0]
    old_aura[code] = v
    if code == 'A076':
        for l in levels(a):
            x = a.get('Cac1', l, None)
            if x is not None:
                a.set('Cac1', round(x * VIPER_AURA_SCALE, 3), l, 2, 1)
    elif users.get(code):
        cap = aura_cap(max(path(u, ref_cost) for u in users[code]))
        for l in levels(a):
            x = a.get('Cac1', l, None)
            if x is not None and x > cap:
                a.set('Cac1', cap, l, 2, 1)
    new_aura[code] = [a.get('Cac1', l) for l in levels(a) if a.get('Cac1', l) is not None][0]

# one damage aura per tower (the Aura tower line keeps its pair)
removed_auras = {}
for o in towers:
    if o.id in ('hatw', 'h050', 'h051'):
        continue
    au = [c for c in abilities(o) if c in old_aura]
    if len(au) > 1:
        keep = max(au, key=lambda c: new_aura[c])
        removed_auras[o.id] = [c for c in au if c != keep]
        o.set('uabi', ','.join(c for c in str(o.get('uabi', 0, '')).split(',') if c not in removed_auras[o.id]))

# ---------------- ability progression: every upgrade improves on its parent ----------------
# Walk upgrade lines from base to top. For each ability category the parent has, the child gets at
# least the parent's value plus one step (clamped to caps that grow with tier); a category the child
# lost is inherited as an improved copy. Changed abilities are cloned per tower so shared ones
# (e.g. one crit used by six Great gems) don't change other towers.
TOP_PATH = 7000                     # reference path gold treated as the top tier for caps
def tier_frac(tid):
    return min(1.0, path(tid, ref_cost) / TOP_PATH)

def category(a):
    o = a.orig
    if o in ('ACct', 'AOcr'):
        return None if is_dummy_crit(a) else 'crit'
    if o in ('ACac', 'AOac'): return 'aura'
    if o == 'SCae' and a.get('Oae2', 1): return 'aspd'
    if o == 'AHad' and (a.get('Had1', 1) or 0) < 0: return 'shred'
    if o == 'AIcb': return 'orb'
    if o == 'Aroc' and a.get('Efk1', 1): return 'barrage'
    if o == 'ANpi' and a.get('Eim1', 1): return 'burn'
    if o == 'Aspo': return 'poison'
    if o == 'AUau' and (a.get('Uau1', 1) or 0) < 0: return 'slow'
    return None

def strength(a, cat):
    """One number per ability for 'is the child at least as good'."""
    if cat == 'crit':
        p, m = crit_of(a); return 1 + p / 100 * (m - 1)
    return {'aura': lambda: a.get('Cac1', 1, 0.15), 'aspd': lambda: a.get('Oae2', 1),
            'shred': lambda: -a.get('Had1', 1), 'orb': lambda: a.get('Iarp', 1, 5) or 5,
            'barrage': lambda: (a.get('Efk1', 1) or 0) * (a.get('Efk3', 1, 3) or 3),
            'burn': lambda: a.get('Eim1', 1), 'poison': lambda: a.get('Spo1', 1, 5) or 5,
            'slow': lambda: -a.get('Uau1', 1)}[cat]()

def improved(src, cat, f):
    """Field values one step better than ability src, clamped to the child's tier caps."""
    if cat == 'crit':
        p, m = crit_of(src)
        cp, cm = CRIT_CAP_CHANCE + 10 * f, CRIT_CAP_MULT + 1 * f        # 30%..40%, x5..x6 by tier
        return {'Ocr1': float(round(min(p + 3, max(p, cp)))), 'Ocr2': float(round(min(m + 0.5, max(m, cm)), 1))}
    if cat == 'aura':                                                    # +5%, up to 10% over the cost cap (max 60%)
        v = src.get('Cac1', 1, 0.15); cap = min(0.6, aura_cap(f * TOP_PATH) + 0.10)
        return {'Cac1': round(min(v + 0.05, max(v, cap)), 3)}
    if cat == 'aspd': return {'Oae2': round(min(src.get('Oae2', 1) + 0.05, 0.8), 3)}
    if cat == 'shred': return {'Had1': float(max(src.get('Had1', 1) - 1, -12))}
    if cat == 'orb': return {'Iarp': int(min((src.get('Iarp', 1, 5) or 5) + 1, 12))}
    if cat == 'barrage':
        return {'Efk1': float(round((src.get('Efk1', 1) or 0) * 1.25)), 'Efk3': int(min((src.get('Efk3', 1, 3) or 3) + 1, 10))}
    if cat == 'burn': return {'Eim1': float(round(src.get('Eim1', 1) * 1.3))}
    if cat == 'poison': return {'Spo1': float(round((src.get('Spo1', 1, 5) or 5) * 1.3))}
    if cat == 'slow': return {'Uau1': float(src.get('Uau1', 1))}
    return {}

FIELD_TYPE = {'Ocr1': 2, 'Ocr2': 2, 'Cac1': 2, 'Oae2': 2, 'Had1': 2, 'Iarp': 0, 'Efk1': 2, 'Efk3': 0, 'Eim1': 2, 'Spo1': 2, 'Uau1': 2}
FIELD_DATA = {'Ocr1': 1, 'Ocr2': 2, 'Cac1': 1, 'Oae2': 2, 'Had1': 1, 'Iarp': 0, 'Efk1': 1, 'Efk3': 3, 'Eim1': 1, 'Spo1': 1, 'Uau1': 1}
_clone_ids = (f'AY{a}{b}' for a in '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ' for b in '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ')
progression = []                    # (tower, category, what changed) for the sheet

def clone(src_code):
    nid = next(_clone_ids)
    while nid in AB:
        nid = next(_clone_ids)
    s = AB[src_code]
    cp = type(s)(s.orig, nid, [list(m) for m in s.mods])
    A.tables[1].append(cp); AB[nid] = cp
    if src_code in old_crit: old_crit[nid] = old_crit[src_code]
    if src_code in old_aura: old_aura[nid] = old_aura[src_code]
    return nid

def set_fields(code, vals):
    a = AB[code]
    for k, v in vals.items():
        a.set(k, v, 1, FIELD_TYPE[k], FIELD_DATA[k])
    if a.orig in ('ACct', 'AOcr'): new_crit[code] = crit_of(a)
    if a.orig in ('ACac', 'AOac'): new_aura[code] = a.get('Cac1', 1)

def best_of(o, cat):
    # kill-scaled multi-level abilities (Ancient Blood Stone crit, Viper aura) keep their own ladder
    cs = [c for c in abilities(o) if category(AB[c]) == cat and len(levels(AB[c])) == 1]
    return max(cs, key=lambda c: strength(AB[c], cat)) if cs else None

def replace_abil(o, old, new):
    lst = str(o.get('uabi', 0, '')).split(',')
    if old in lst: lst[lst.index(old)] = new
    else: lst.append(new)
    o.set('uabi', ','.join(c for c in lst if c))

by_ref = sorted(towers, key=lambda o: path(o.id, ref_cost))
for o in by_ref:
    ps = [p for p in parents.get(o.id, []) if p in UN and UN[p] in towers]
    if not ps:
        continue
    par = UN[min(ps, key=lambda p: path(p, ref_cost))]
    f = tier_frac(o.id)
    for cat in ('crit', 'aura', 'aspd', 'shred', 'orb', 'barrage', 'burn', 'poison', 'slow'):
        src = best_of(par, cat)
        if src is None:
            continue
        want = improved(AB[src], cat, f)
        mine = best_of(o, cat)
        if mine is not None:
            trial = {k: v for k, v in want.items()}
            cur = AB[mine]
            # keep whichever is better field by field
            for k, v in list(trial.items()):
                cv = cur.get(k, 1)
                if cv is not None and ((k == 'Had1' and cv < v) or (k != 'Had1' and k != 'Uau1' and cv > v)):
                    trial[k] = cv
            if all(cur.get(k, 1) == v for k, v in trial.items()):
                continue
            nid = clone(mine); set_fields(nid, trial); replace_abil(o, mine, nid)
            progression.append((clean(o.get('unam')), cat, 'improved'))
        else:
            if cat == 'aura' and any(category(AB[c]) == 'aura' for c in abilities(o)):
                continue
            nid = clone(src); set_fields(nid, want); replace_abil(o, None, nid)
            progression.append((clean(o.get('unam')), cat, f'inherited from {clean(par.get("unam"))}'))

def crit_mult(o, table):
    cs = [table[c] for c in abilities(o) if c in table]
    cm, left = 0.0, 1.0
    for p, mult in sorted(cs, key=lambda c: -c[1]):
        q = min(p, 100) / 100; cm += left * q * mult; left *= 1 - q
    return cm + left, cs

def gives_aura(o):
    return any(c in old_aura for c in abilities(o))

# ---------------- tower damage ----------------
# final towers (nothing upgrades from them) deal at least what Secret gem does; GOD Shadow's cheap
# Professional King route had left it ~30% below the other finals
# (by the upgrade tree, not name colour: Serendibite and Atomic are green-named finals)
FINAL_MIN_PATH = 2500                # reference gold: excludes base gems, slates and cheap specials
FINAL_TOWERS = {o.id for o in towers if not str(o.get('uupt', 0, '') or '') and path(o.id, ref_cost) >= FINAL_MIN_PATH}
FINAL_DPS = (DPS_BASE + DPS_PER_GOLD * path('h05C', ref_cost)) * SUPPORT_FACTOR   # Secret gem's target DPS
# Universe had cooldown 0 in v7.9 (attacks as fast as its animation allows, 8,000 damage) and was never
# rebalanced; it gets Galaxy's 1.5 s and the normal damage rule
# Atomic attacks at its old gamma rays' speed; its damage per hit follows from the same rule
FIX_COOLDOWN = {'h05B': 1.5, 'h04Z': 0.2}
tower_rows = []
for o in towers:
    b = BASE[o.orig]
    if o.id in FIX_COOLDOWN:
        o.set('ua1c', FIX_COOLDOWN[o.id])
    base_dmg = o.get('ua1b', 0, 0) or 0
    dice = o.get('ua1d', 0, b['dice']); sides = o.get('ua1s', 0, b['sides']); cd = o.get('ua1c', 0, b['cd'])
    attacks = base_dmg > 0 and cd and cd > 0.0001 and (o.orig != 'ncop' or o.id == 'n00H')
    avg_old = base_dmg + dice * (sides + 1) / 2
    cm_old, cs_old = crit_mult(o, old_crit); cm_new, cs_new = crit_mult(o, new_crit)
    p_old, p_new, p_ref = path(o.id, old_cost), path(o.id, new_cost), path(o.id, ref_cost)
    eff_old = avg_old / cd * cm_old if attacks else 0
    avg_new = avg_old; note = ''
    if attacks and p_ref > 0:
        target = (DPS_BASE + DPS_PER_GOLD * p_ref) * (SUPPORT_FACTOR if gives_aura(o) else 1.0)
        if o.id in FINAL_TOWERS:      # final towers are gated by recipes, not gold: none below the floor
            target = max(target, FINAL_DPS)
        cur = avg_old / cd * cm_new
        if p_ref > CHEAP_PATH or cur > 1.5 * target:
            avg_new = target * cd / cm_new
            note = 'set to target'
        if avg_new != avg_old:
            nb = max(1, round(avg_new - dice * (sides + 1) / 2))
            o.set('ua1b', nb)
            avg_new = nb + dice * (sides + 1) / 2
    if new_cost[o.id] != old_cost[o.id]:
        o.set('ugol', new_cost[o.id])
    eff_new = avg_new / cd * cm_new if attacks else 0
    tower_rows.append(dict(
        id=o.id, name=clean(o.get('unam')), tier=tier(o),
        old_cost=old_cost[o.id], new_cost=new_cost[o.id], old_path=p_old, new_path=p_new,
        old_avg_dmg=round(avg_old), new_avg_dmg=round(avg_new), cd=round(cd, 2) if cd else '',
        old_crit=' + '.join(f'{p:g}%x{x:g}' for p, x in cs_old), new_crit=' + '.join(f'{p:g}%x{x:g}' for p, x in cs_new),
        old_eff_dps=round(eff_old), new_eff_dps=round(eff_new),
        old_aura=' + '.join(f'+{old_aura[c]*100:g}%' for c in orig_abil[o.id] if c in old_aura),
        new_aura=' + '.join(f'+{new_aura[c]*100:g}%' for c in abilities(o) if c in old_aura),
        dps_per_1k=round(eff_new / p_new * 1000) if p_new and eff_new else '',
        note=note))

# ---------------- tooltips ----------------
# a number right after a |cAARRGGBB colour code must not swallow the code's digits
_NUM = r'(?:(?<=\|c[0-9a-fA-F]{8})|(?<![\w.]))'
CRIT_RE = re.compile(_NUM + r'(\d+)% ((?:[Cc]hance )?to do|to) (\d+)x')
AURA_RE = re.compile(_NUM + r'(\d+)%(?=( more)? [Dd]amage)')

def put_crits(s, crits):
    """Rewrite every 'N% chance to do Mx' phrase; biggest old multiplier gets the biggest new crit."""
    ms = list(CRIT_RE.finditer(s))
    if not ms or not crits:
        return s
    new = sorted(crits, key=lambda c: -c[1])
    rank = sorted(range(len(ms)), key=lambda k: -int(ms[k].group(3)))
    repl = {k: new[min(r, len(new) - 1)] for r, k in enumerate(rank)}
    out, last = [], 0
    for k, mm in enumerate(ms):
        p, x = repl[k]
        out.append(s[last:mm.start()] + f'{p:g}% {mm.group(2)} {x:g}x'); last = mm.end()
    return ''.join(out) + s[last:]

def put_aura(s, pct):
    return AURA_RE.sub(f'{round(pct * 100)}%', s)

def retext(s, o, row, ability=None, lvl=1):
    """Tower tooltip (ability=None) or one level of one of its ability tooltips."""
    if not isinstance(s, str) or not s:
        return s
    if ability is None:
        if row['old_crit'] != row['new_crit']:
            s = put_crits(s, [new_crit[c] for c in abilities(o) if c in new_crit])
        if row['old_aura'] != row['new_aura']:
            s = put_aura(s, sum(new_aura[c] for c in abilities(o) if c in old_aura))
        if row['new_avg_dmg'] != row['old_avg_dmg']:
            s = re.sub(r'(Damage:(\|r)?\s*)\d[\d,]*', lambda mm: mm.group(1) + str(row['new_avg_dmg']), s, count=1)
    elif ability in new_crit and old_crit[ability] != new_crit[ability]:
        s = put_crits(s, [crit_of(AB[ability], lvl)])
    elif ability in old_aura and AB[ability].get('Cac1', lvl) is not None:
        s = put_aura(s, AB[ability].get('Cac1', lvl))
    return s

TAG = '|n|cff99ccff[Rebalanced]|r '
for o, row in zip(towers, tower_rows):
    changed = (row['old_cost'] != row['new_cost'] or row['old_avg_dmg'] != row['new_avg_dmg']
               or row['old_crit'] != row['new_crit'] or row['old_aura'] != row['new_aura'])
    tub = o.get('utub', 0, None)
    if tub is not None:
        tub = retext(tub, o, row)
        if changed and row['new_eff_dps']:
            tub += f"{TAG}Avg dmg {row['new_avg_dmg']:,}, ~{row['new_eff_dps']:,} DPS with crits."
        o.set('utub', tub)
for c in set(new_crit) | {c for c in old_aura if old_aura[c] != new_aura[c]}:
    a = AB[c]
    for l in levels(a):
        t = a.get('aub1', l, None)
        if t is not None:
            a.set('aub1', retext(t, None, None, c, l), l, 3)

# Atomic is the all-target gem: its gamma rays become the Opal line's MAX ability (same 10 targets; a wave is 10 creeps),
# with the damage and cooldown fields following Atomic's own attack
ATOMIC_MAX_TARGETS = 10
_o = UN['h04Z']; _row = next(r for r in tower_rows if r['id'] == 'h04Z')
_abil = {AB[c].orig: AB[c] for c in abilities(_o)}
_max, _burn, _slow = _abil['Aroc'], _abil['ANpi'], _abil['AUau']
_max.set('anam', 'MAX Abilities'); _max.set('atp1', '|cff33ff33MAX Abilities|r', 1, 3)
_max.set('Efk1', float(_row['new_avg_dmg']), 1); _max.set('Efk3', ATOMIC_MAX_TARGETS, 1); _max.set('acdn', float(_row['cd']), 1)
_o.set('udp1', 0.1, 0, 2); _o.set('ubs1', 0.1, 0, 2)   # short attack animation so it can really fire every 0.2 s
_range = int(_max.get('aare', 1)); _burn_dps = int(_burn.get('Eim1', 1))
_slow_pct = round(-_slow.get('Uau1', 1) * 100); _slow_range = int(_slow.get('aare', 1))
_max.set('aub1', f"MAX can attack up to {ATOMIC_MAX_TARGETS} targets within {_range} range at the same time.", 1, 3)
_burn.set('aub1', f"Uranium will burn enemies {_burn_dps} damage per second within {int(_burn.get('aare', 1))} range.", 1, 3)
_slow.set('aub1', f"Any unit within {_slow_range} range of uranium is slowed {_slow_pct}%.", 1, 3)
_t = _o.get('utub', 0)
_old = 'Effect slows within 30% to 5x damage.'
assert _old in _t and '0.50 seconds' in _t
_t = _t.replace('0.50 seconds', f"{_row['cd']:.2f} seconds")
_o.set('utub', _t.replace(_old, f"MAX: attacks up to {ATOMIC_MAX_TARGETS} targets within {_range} range at the same time. "
                                f"Slows enemies within {_slow_range} range by {_slow_pct}%. 30% chance to do 5x damage."))

# ---------------- slates ----------------
def scale_levels(code, fids, growth, levels=11):
    """Level L of each field = level 1 value x growth^(L-1), keeping the field's type and data column."""
    a = AB[code]
    for fid in fids:
        base = next(mm for mm in a.mods if mm[0] == fid and mm[2] == 1)
        for l in range(1, levels + 1):
            a.set(fid, float(round(base[4] * growth ** (l - 1))), l, base[1], base[3])

def per_level_copy(code, levels):
    """Give a 1-level ability more levels: every level-1 field is copied to levels 2..levels."""
    a = AB[code]
    for mm in [list(x) for x in a.mods if x[2] == 1]:
        for l in range(2, levels + 1):
            if not any(x[0] == mm[0] and x[2] == l for x in a.mods):
                a.mods.append([mm[0], mm[1], l, mm[3], mm[4], mm[5]])
    a.set('alev', levels)

# Elder Slate: spell damage grows with stars (the script already raises the spell level by 1 per 10 kills)
for code, (_, fids) in ELDER_SPELLS.items():
    scale_levels(code, fids, ELDER_STAR_GROWTH)
for code, (cap, src, k) in ELDER_CAPS.items():
    base = next(mm for mm in AB[code].mods if mm[0] == cap and mm[2] == 1)
    for l in range(1, 12):
        AB[code].set(cap, float(AB[code].get(src, l) * k), l, base[1], base[3])
def elder_dmg(code, l, fid=None):
    return int(AB[code].get(fid or ELDER_SPELLS[code][1][0], l))
K = max(1, round(PRICE_SCALE * 100))              # gold procs pay K% of v7.9 (prices are scaled the same way)
SPELL_GOLD = max(1, round(3 * PRICE_SCALE))
def elder_text(l):
    fr = AB['A05W']
    return (f"Chance to cast per attack ({l - 1}/10 stars):|n"
            f"5% Frost Nova ({elder_dmg('A060', l, 'Ufn1'):,} to the target, {elder_dmg('A060', l, 'Ufn2'):,} around it)|n"
            f"5% Thunder Clap ({elder_dmg('A05X', l):,} damage)|n"
            f"5% Fan of Knives ({elder_dmg('A05Z', l):,} damage)|n"
            f"7% {int(fr.get('Ufa2', l))} Armor spell (last {fr.get('adur', l):g} sec)|n"
            f"5% Shockwave ({elder_dmg('A062', l):,} damage)|n"
            f"5% Gold shot ((5 + kills/10) x {K}% gold)|n"
            f"5% Forked Lightning ({elder_dmg('A063', l):,} damage)|n"
            f"8% Poison Shot ({elder_dmg('A05Y', l, 'Esh5'):,} + {elder_dmg('A05Y', l, 'Esh1'):,} decaying)|n"
            f"{TAG}Spell damage x{ELDER_STAR_GROWTH:g} per star (10 kills), up to x{ELDER_STAR_GROWTH ** 10:,.0f} at 10 stars.")
for l in range(1, 12):
    AB['A061'].set('aub1', elder_text(l), l, 3)
_t = AB['A064'].get('aub1', 1)
assert '45% chance to cast spells around 250 damage.' in _t
AB['A064'].set('aub1', _t.replace('45% chance to cast spells around 250 damage.',
               f"45% chance to cast spells: {elder_dmg('A062', 1)}-{elder_dmg('A063', 1)} damage, x{ELDER_STAR_GROWTH:g} per star "
               f"(10 kills), up to {elder_dmg('A063', 11):,} at 10 stars."), 1, 3)

# Wraith Slate: Incinerate gets 11 levels, set from its stars by the kill trigger (script below)
per_level_copy('A02V', 11)
scale_levels('A02V', ['Nic1', 'Nic2'], WRAITH_STAR_GROWTH)
for l in range(1, 12):
    a = AB['A02V']
    a.set('aub1', f"Each attack made is enhanced with living flames that cling to the target. These flames add {int(a.get('Nic1', l)):,} damage on the first attack, "
                  f"twice as much on the second attack, three times as much on the third attack, etc. If a unit dies while under this effect, it is incinerated, "
                  f"causing {int(a.get('Nic2', l)):,} damage to all nearby units within {a.get('Nic3', 1):g} range. Lasts {a.get('adur', 1):g} seconds."
                  f"|n{TAG}Stars: {l - 1}/10. Flame damage x{WRAITH_STAR_GROWTH:g} per star (10 kills).", l, 3)
_t = AB['A02W'].get('aub1', 1)
assert 'extra stacking 35 damage to a unit after each sucessful attack.' in _t
AB['A02W'].set('aub1', _t.replace('extra stacking 35 damage to a unit after each sucessful attack.',
               f"stacking flames: +{int(AB['A02V'].get('Nic1', 1))} damage per consecutive attack on a unit, x{WRAITH_STAR_GROWTH:g} per star "
               f"(10 kills), {int(AB['A02V'].get('Nic1', 11)):,} at 10 stars."), 1, 3)

# gold procs: tooltips follow the scaled script amounts (script section)
for o in A.all():
    for mm in o.mods:
        if mm[0] == 'aub1' and isinstance(mm[4], str):
            mm[4] = mm[4].replace('5% +3 Gold spell', f'5% +{SPELL_GOLD} Gold spell').replace(
                'give the half the current level number in gold', f'give the current level number x {K / 200:g} in gold')

# ---------------- creeps ----------------
lines = re.sub(r'[\r\n]+', '\n', raw_j.decode('latin1')).split('\n')
def read_xv(first):
    i = next(k for k, l in enumerate(lines) if l.startswith(first)); w = {}
    for l in lines[i:i + 60]:
        mm = re.match(r"set Xv\[(\$?[0-9A-Fa-f]+)\]='(\w{4})'", l)
        if mm:
            k = mm.group(1); w[int(k[1:], 16) if k.startswith('$') else int(k)] = mm.group(2)
    return w
normal = read_xv("set Xv[1]='h00D'"); extreme = read_xv("set Xv[17]='h02I'")
assert len(normal) == 50, len(normal)

DMG = {}
for ln in misc.splitlines():
    mm = re.match(r'DamageBonus(\w+)=([\d.,]+)', ln.strip())
    if mm: DMG[mm.group(1).lower()] = [float(v) for v in mm.group(2).split(',')]
COL = {'small': 0, 'medium': 1, 'large': 2, 'heavy': 2, 'fort': 3, 'normal': 4, 'hero': 5, 'divine': 6, 'none': 7}
def red(ar): return 0.06 * ar / (1 + 0.06 * ar) if ar >= 0 else -(1 - 0.94 ** -ar)
def ehp(hp, ar, t): return hp / ((1 - red(ar)) * DMG['pierce'][COL.get(t, 7)])

def life_bonus_abilities(o):
    """Item 'life bonus' abilities on a unit, e.g. Phoenix carries 3 x +99,999 HP."""
    return [c for c in abilities(o) if AB[c].get('Ilif', 1) is not None]

def hidden_hp(o):
    return sum(AB[c].get('Ilif', 1) for c in life_bonus_abilities(o))

def strip_life_bonus(o):
    lb = life_bonus_abilities(o)
    if lb:
        o.set('uabi', ','.join(c for c in str(o.get('uabi', 0, '')).split(',') if c and c not in lb))

def cstats(uid):
    o = UN[uid]
    bb, bd, bs = o.get('ubba', 0, 0), o.get('ubdi', 0, 0), o.get('ubsi', 0, 0)
    # real HP = base HP + hidden life-bonus abilities
    return dict(hp=o.get('uhpm', 0, 0) + hidden_hp(o), hidden=hidden_hp(o), armor=o.get('udef', 0, CREEP_BASE['udef']),
                armt=o.get('udty', 0, CREEP_BASE['udty']), air=o.get('umvt', 0, '') == 'fly',
                bounty=bb + bd * (bs + 1) / 2, name=clean(o.get('unam')))

old = {w: cstats(normal[w]) for w in range(1, 51)}

# Extreme mode only swaps ground creeps. Give air waves (from 17 on) their own Extreme copy, so
# Normal and Extreme can be tuned separately; the copies are added to the Extreme wave table.
EXT_FROM = min(extreme)
new_ext_ids = iter(f'h0A{k}' for k in '0123456789ABCDEF')
added_ext = {}
for w in range(EXT_FROM, 51):
    if w in extreme:
        continue
    src = UN[normal[w]]
    nid = next(new_ext_ids)
    assert nid not in UN, nid
    cp = type(src)(src.orig, nid, [list(m) for m in src.mods])
    cp.set('unam', 'Extreme ' + clean(src.get('unam')))
    U.tables[1].append(cp); UN[nid] = cp
    extreme[w] = nid; added_ext[w] = nid
old_ext = {w: cstats(extreme[w]) for w in extreme}
# income first: the board model needs the gold a player has before each wave
gold_old_w = {w: old[w]['bounty'] * 10 + 5 + 2 * w for w in range(1, 51)}
assert all(gold_new_w[w] == old[w]['bounty'] * 10 + END_BONUS[0] + END_BONUS[1] * w for w in range(1, 51))
S50 = SPEND * tower_gold[50]
# expected chosen Perfect gems collected before each wave (5 gems x per-gem chance, each chancing round)
gems_before = {w: sum(5 * sinks[k]['p_gem'] for k in range(1, w) if sinks[k]['chance']) for w in sinks}

def setup_bonus(w):
    return CHANCE_BONUS * gems_before[w] / gems_before[50]

def board(w, spend=1.0, aura=1.0, shred=1.0, slate=1.0, chance=1.0):
    """Model of a board at wave w: (DPS incl. auras and setup bonus, armor shred, share of HP burned by slates)."""
    s = SPEND * spend * tower_gold[w]; prog = min(1.0, s / S50)    # auras, shred and slates are maxed out by wave 50
    # damage per gold actually paid = DPS_PER_GOLD per reference gold / PRICE_SCALE
    dps = (s * DPS_PER_GOLD / (PRICE_SCALE * PRICE_UP) * MIX + w * (20 + 2 * w)) * (1 + AURA_FULL * aura * prog) * (1 + chance * setup_bonus(w))
    return dps, SHRED_FULL * shred * prog, SLATE_FULL * slate * min(1.0, 1.5 * prog)

def secs(hp, armor, armt, w, extra_armor, air=False, **kw):
    """Seconds of non-stop fire the modelled board needs for a wave of 10 such creeps.
    Air: no 1.75x pierce bonus assumed (mixed attack types) and only AIR_COVER of the board shoots."""
    dps, shred, slate = board(w, **kw)
    armt = 'fort'           # towers' attack types are mixed: calibrate every creep as armored
    if air:
        dps *= AIR_COVER
    return 10 * ehp(hp * (1 - slate), armor + extra_armor - shred, armt) / dps

wave_rows = []; cum_old = cum_new = 0
for w in range(1, 51):
    c = old[w]; boss = c['name'].startswith('Summon') and w % 7 == 0
    hp, ar, at = c['hp'], c['armor'], REPLACE_ARMOR_TYPE.get(c['armt'], c['armt'])
    has_ext = w in extreme and extreme[w] != normal[w]
    e = old_ext.get(w)
    ext_hp = ext_ar = None
    if w > 30:
        ar = round(armor_at(w) * AIR_ARMOR) if c['air'] else armor_at(w)
    if w >= CALIB_FROM:
        # HP that makes the modelled full board need target_secs(w) of fire
        t = target_secs(w) * (boss_mult(w) if boss else 1.0)
        rnd = lambda x: int(round(x, -1 if x < 10000 else -2))
        floor = lambda new, orig: max(new, orig) if w <= ORIG_FLOOR_TO else new
        if has_ext:
            ext_ar = ar + (e['armor'] - c['armor'])
            ext_at = REPLACE_ARMOR_TYPE.get(e['armt'], e['armt'])
            ext_hp = rnd(EXT_HP_MULT * late_mult(w) * ext_nerf(w) * ext_ground(w, c['air']) * floor(rnd(t / secs(1.0, ext_ar, ext_at, w, EXT_ARMOR, air=c['air'])), int(e['hp'] * EXT_MID_MULT)))
            ext_hp = EXT_HP_SET.get(w, ext_hp)
            if c['air'] and w >= 48:
                ext_hp = rnd(ext_hp * AIR_AFTER_UNIVERSE)
            hp = floor(rnd(t * NORMAL_SHARE / secs(1.0, ar, at, w, -2, air=c['air'])), c['hp'])
        else:   # one creep for both modes
            hp = ext_hp = floor(rnd(t * SHARED_SHARE / secs(1.0, ar, at, w, EXT_ARMOR, air=c['air'])), c['hp'])
    o = UN[normal[w]]
    strip_life_bonus(o)
    o.set('uhpm', int(hp)); o.set('udef', int(ar))
    if at != c['armt']: o.set('udty', at)
    ext = None
    if w in extreme:
        o2 = UN[extreme[w]]
        if ext_hp is None:
            ext_hp = int(round(hp * e['hp'] / c['hp'], -1)) if has_ext else hp
            ext_ar = int(ar + (e['armor'] - c['armor']))
        eat = REPLACE_ARMOR_TYPE.get(e['armt'], e['armt'])
        strip_life_bonus(o2)
        o2.set('uhpm', int(ext_hp)); o2.set('udef', int(ext_ar))
        if eat != e['armt']: o2.set('udty', eat)
        ext = (e['hp'], e['armor'], int(ext_hp), int(ext_ar), eat)
    cum_old += gold_old_w[w]; cum_new += gold_new_w[w]
    xe_hp, xe_ar, xe_at = (ext[2], ext[3], ext[4]) if ext else (hp, ar, at)
    wave_rows.append(dict(
        wave=w, creep=f"{c['name']} ({normal[w]})", kind='boss' if boss else 'air' if c['air'] else 'ground',
        old_hp=c['hp'], new_hp=int(hp), old_armor=c['armor'], new_armor=int(ar), old_type=c['armt'], new_type=at,
        old_ehp=round(ehp(c['hp'], c['armor'] - 2, c['armt'])), new_ehp=round(ehp(hp, ar - 2, at)),
        old_wave_gold=gold_old_w[w], new_wave_gold=gold_new_w[w], old_cum_gold=cum_old, new_cum_gold=cum_new,
        ext_old_hp=ext[0] if ext else '', ext_new_hp=ext[2] if ext else '',
        ext_old_armor=ext[1] if ext else '', ext_new_armor=ext[3] if ext else '',
        secs_ext_full=round(secs(xe_hp, xe_ar, xe_at, w, EXT_ARMOR, air=c['air']), 1),
        secs_ext_partial=round(secs(xe_hp, xe_ar, xe_at, w, EXT_ARMOR, air=c['air'], **PARTIAL), 1),
        secs_normal_full=round(secs(hp, ar, at, w, -2, air=c['air']), 1),
        secs_normal_partial=round(secs(hp, ar, at, w, -2, air=c['air'], **PARTIAL), 1)))

# ---------------- new waves 51..LAST_WAVE ----------------
# Copies of wave 50 (ground) and wave 48 (air) with new names, models and stats. HP from the same board model.
TEMPLATE = {'ground': ('h04H', 'h04P'), 'air': ('h04J', extreme[48])}
SPEED = {'ground': (480, 522), 'air': (380, 420), 'boss': (450, 500), 'boss air': (360, 400)}
_new_ids = iter(f'h0B{k}' for k in '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ')
def new_creep(src_id, name, model, scale, hp, armor, speed, bnty, pts):
    nid = next(_new_ids)
    assert nid not in UN, nid
    src = UN[src_id]
    cp = type(src)(src.orig, nid, [list(m) for m in src.mods])
    U.tables[1].append(cp); UN[nid] = cp
    strip_life_bonus(cp)
    for fid, v in (('unam', name), ('umdl', model), ('usca', float(scale)), ('uhpm', int(hp)), ('udef', int(armor)),
                   ('umvs', int(speed)), ('ubba', int(bnty)), ('upoi', int(pts))):
        cp.set(fid, v)
    return nid
added_new = {}
for w in range(51, LAST_WAVE + 1):
    name, kind, model, scale, bnty, pts = NEW_WAVES[w]
    air = 'air' in kind; boss = 'boss' in kind
    tn, tx = TEMPLATE['air' if air else 'ground']
    ar = armor_at(w)
    t = target_secs(w) * (boss_mult(w) if boss else 1.0)
    rnd = lambda x: int(round(x, -1 if x < 10000 else -2))
    hp = rnd(t * NORMAL_SHARE / secs(1.0, ar, 'fort', w, -2, air=air))
    ext_hp = rnd(EXT_HP_MULT * late_mult(w) * ext_nerf(w) * ext_ground(w, air) * EXT_AIR_LATE.get(w, 1.0) * (AIR_AFTER_UNIVERSE if air else 1.0) * t / secs(1.0, ar, 'fort', w, EXT_ARMOR, air=air))
    sn, sx = SPEED[kind]
    nid = new_creep(tn, name, model, scale, hp, ar, sn, bnty, pts)
    xid = new_creep(tx, ('' if name.startswith('Summon') else 'Extreme ') + name, model, scale, ext_hp, ar, sx, bnty, pts)
    normal[w] = nid; extreme[w] = xid; added_new[w] = (nid, xid)
    at = UN[nid].get('udty', 0, CREEP_BASE['udty']); xat = UN[xid].get('udty', 0, CREEP_BASE['udty'])
    cum_new += gold_new_w[w]
    wave_rows.append(dict(
        wave=w, creep=f"{name} ({nid}) [new]", kind='boss' if boss else 'air' if air else 'ground',
        old_hp='', new_hp=hp, old_armor='', new_armor=ar, old_type='', new_type=at,
        old_ehp='', new_ehp=round(ehp(hp, ar - 2, at)),
        old_wave_gold='', new_wave_gold=gold_new_w[w], old_cum_gold='', new_cum_gold=cum_new,
        ext_old_hp='', ext_new_hp=ext_hp, ext_old_armor='', ext_new_armor=ar,
        secs_ext_full=round(secs(ext_hp, ar, xat, w, EXT_ARMOR, air=air), 1),
        secs_ext_partial=round(secs(ext_hp, ar, xat, w, EXT_ARMOR, air=air, **PARTIAL), 1),
        secs_normal_full=round(secs(hp, ar, at, w, -2, air=air), 1),
        secs_normal_partial=round(secs(hp, ar, at, w, -2, air=air, **PARTIAL), 1)))
# unit level = wave number (shown in game)
for w in WAVES:
    for uid in {normal[w], extreme.get(w, normal[w])}:
        UN[uid].set('ulev', w)
LAST = wave_rows[-1]

# ---------------- Boss COVID (damage test after the last wave) ----------------
# HP = base HP + life-bonus abilities + Strength x StrHitPointBonus; Strength comes from
# 10 item abilities (+99,999 each) plus hero base/level gain (the script sets level 50).
STR_HP = float(re.search(r'StrHitPointBonus=([\d.]+)', misc).group(1))
covid = [UN['H036'], UN['H04B']]
str_abil = [c for c in abilities(covid[0]) if AB[c].get('Istr', 1)]
def covid_hp(o, str_each=None):
    s = o.get('ustr', 0, 0) + o.get('ustp', 0, 0) * 49
    s += sum(str_each if str_each is not None else AB[c].get('Istr', 1) for c in str_abil)
    return o.get('uhpm', 0, 0) + hidden_hp(o) + s * STR_HP
covid_old = covid_hp(covid[0])
base_part = covid_hp(covid[0], 0)
assert all(set(abilities(o)) >= set(str_abil) for o in covid)
def covid_str(row, mult):
    """Strength per item ability so the boss takes mult x the fire of the whole Extreme wave in row."""
    wave_ehp = 10 * ehp(row['ext_new_hp'], row['ext_new_armor'] + EXT_ARMOR, 'fort')
    cv_armor = (covid[0].get('udef', 0, 0) or 0) + EXT_ARMOR
    target = mult * wave_ehp * (1 - red(cv_armor)) * DMG['pierce'][COL.get(covid[0].get('udty', 0, 'hero'), 5)]
    return max(0, round((target - base_part) / STR_HP / len(str_abil)))
# both bosses (H04B Race Mode, H036 Classic Mode) come after LAST_WAVE and share the Strength items
str_each = covid_str(LAST, COVID_LAST_MULT / (ext_nerf(LAST_WAVE) * ext_ground(LAST_WAVE, 'air' in NEW_WAVES[LAST_WAVE][1])))   # COVID keeps its HP
for c in str_abil:
    AB[c].set('Istr', int(str_each), 1, 0, 2)
covid_new = covid_hp(covid[1])
classic_covid_new = covid_hp(covid[0])

# Classic Mode's mid-game damage tests (after levels 14 and 28; killing one pays extra gold).
# v7.9: 5,250 and 100,000 HP, divine armor - trivial against v8 boards. Now CLASSIC_TEST_MULT x the fire the
# whole Extreme wave before them takes, fortified armor.
CLASSIC_TESTS = {'h02S': 14, 'h02T': 28}
CLASSIC_TEST_MULT = 1.0
classic_tests = {}
for uid, w in CLASSIC_TESTS.items():
    o = UN[uid]; row = wave_rows[w - 1]
    xhp = row['ext_new_hp'] or row['new_hp']; xar = row['ext_new_armor'] if row['ext_new_armor'] != '' else row['new_armor']
    target = CLASSIC_TEST_MULT * 10 * ehp(xhp, xar + EXT_ARMOR, 'fort')
    ar = o.get('udef', 0, 0) or 0
    hp = int(round(target * (1 - red(ar + EXT_ARMOR)) * DMG['pierce'][COL['fort']], -2))
    classic_tests[uid] = (clean(o.get('unam')), w, o.get('uhpm', 0, 0), hp)
    o.set('uhpm', hp)
    o.set('udty', 'fort')

# ---------------- script ----------------
j = raw_j
ext_anchor = b"set Xv[17]='h02I'"
assert j.count(ext_anchor) == 1, 'extreme wave table'
j = j.replace(ext_anchor, ext_anchor + b''.join(f"\nset Xv[{w}]='{nid}'".encode() for w, nid in added_ext.items()))
# waves 51..LAST_WAVE: extend both wave tables, and move every 'last wave' check (8 players) from 50 to LAST_WAVE
for anchor, k in ((b"set Xv[50]='h04H'", 0), (b"set Xv[50]='h04P'", 1)):
    assert j.count(anchor) == 1, anchor
    j = j.replace(anchor, anchor + b''.join(f"\nset Xv[{w}]='{ids[k]}'".encode() for w, ids in added_new.items()))
for p in range(1, 9):
    for old, new, cnt in ((f'(Ex[{p}]==50)', f'(Ex[{p}]=={LAST_WAVE})', 2), (f'(Ex[{p}]!=50)', f'(Ex[{p}]!={LAST_WAVE})', 1)):
        assert j.count(old.encode()) == cnt, old
        j = j.replace(old.encode(), new.encode())
assert j.count(b' has finished level 50! ') == 8
j = j.replace(b' has finished level 50! ', f' has finished level {LAST_WAVE}! '.encode())
n_bonus = j.count(b'(5+(vv*2))')
assert n_bonus == 3, n_bonus
j = j.replace(b'(5+(vv*2))', f'({END_BONUS[0]}+(vv*{END_BONUS[1]}))'.encode())

# on-hit gold procs pay in the new (scaled) prices too: Elder Slate 5 + kills/10, Spell Slate 3,
# Lucky China Jade wave/2 (and its other-players branch)
for old, new, cnt in [
    (b'(5+(GetUnitUserData(GetAttacker())/$A))', f'((5+(GetUnitUserData(GetAttacker())/$A))*{K}/100)'.encode(), 2),
    (b'AdjustPlayerStateBJ(3,GetOwningPlayer(GetAttacker())', f'AdjustPlayerStateBJ({SPELL_GOLD},GetOwningPlayer(GetAttacker())'.encode(), 1),
    (b'("3"+" Gold!")', f'("{SPELL_GOLD}"+" Gold!")'.encode(), 1),
    (b'AdjustPlayerStateBJ((vv/2),GetOwningPlayer(GetAttacker())', f'AdjustPlayerStateBJ((vv*{K}/200),GetOwningPlayer(GetAttacker())'.encode(), 1),
    (b'AdjustPlayerStateBJ((Ex[bj_forLoopAIndex]/2)', f'AdjustPlayerStateBJ((Ex[bj_forLoopAIndex]*{K}/200)'.encode(), 1),
]:
    assert j.count(old) == cnt, old
    j = j.replace(old, new)

# Wraith Slate: Incinerate level follows its stars (1 + kills/10, max 11), right after the kill counter goes up
kill_line = b'call SetUnitUserData(GetKillingUnit(),(GetUnitUserData(GetKillingUnit())+1))'
assert j.count(kill_line) == 1, 'kill counter'
code = """function gsrStar takes unit u returns nothing
if GetUnitTypeId(u)=='n005' then
call SetUnitAbilityLevel(u,'A02V',IMinBJ(11,1+GetUnitUserData(u)/10))
endif
endfunction
"""
i = j.index(kill_line); f = j.rindex(b'function ', 0, i)
j = j[:f] + code.encode() + j[f:]
j = j.replace(kill_line, kill_line + b'\ncall gsrStar(GetKillingUnit())')

# ---------------- write map ----------------
# map name shown in the lobby / map list: string table entry and the 512-byte file header
old_name = f"[BK's] Gem TD {OLD_VERSION}".encode(); new_name = f"[BK's] Gem TD {VERSION}".encode()
wts = m.read('war3map.wts')
assert wts.count(old_name) == 1, 'map name in war3map.wts'
wts = wts.replace(old_name, new_name)
# author: Trung Le, keeping credit to the original author (Bryan K / Bryvx)
AUTHOR = 'Trung Le'
for old, new in ((b'Bryan K (Bryvx UsWest)', f'{AUTHOR} (original map by Bryan K / Bryvx UsWest)'.encode()),
                 (b'Map by Bryvx', f'Map by Bryvx, {VERSION} rebalance by {AUTHOR}'.encode()),
                 (b'Map has Legend gem, Infinity Stone, Atomic', f'Map has Legend gem, Infinity Stone, Atomic\r\nOriginal map by Bryvx, {VERSION} by {AUTHOR}'.encode())):
    assert wts.count(old) == 1, old
    wts = wts.replace(old, new)
# Classic Mode (nx==1, shared level counter vv) ended after level 42 in v7.9.
# It now runs to LAST_WAVE like Race Mode; damage tests after 14, 28 and LAST_WAVE.
for old, new, cnt in ((b'(vv<=41)', f'(vv<={LAST_WAVE - 1})', 1), (b'(vv==42)', f'(vv=={LAST_WAVE})', 3), (b'(vv>=42)', f'(vv>={LAST_WAVE})', 1)):
    assert j.count(old) == cnt, old
    j = j.replace(old, new.encode())
# Race Mode (nx==2, each player's own level Ex[p]) intro
_race = b'The first Player to defeat level 50 wins! '
assert j.count(_race) == 1, 'race mode message'
j = j.replace(_race, f'The first Player to defeat level {LAST_WAVE} wins! '.encode())
_air = b' , 32 , 36 , 40 )|r'
assert j.count(_air) == 1, 'classic air levels message'
j = j.replace(_air, b' , 32 , 36 , 40 , 44 , 48 , ' + ' , '.join(str(w) for w in NEW_WAVES if 'air' in NEW_WAVES[w][1]).encode() + b' )|r')
_thanks = b'Thanks for playing [BK\'s] Gem Tower Defense|r - Bryvx'
assert j.count(_thanks) == 1, 'thanks message'
j = j.replace(_thanks, f'Thanks for playing [BK\'s] Gem Tower Defense|r - Bryvx (original), {AUTHOR} ({VERSION})'.encode())

# in-game changelog quest for the new version (newest changelog quest is listed first)
CHANGELOG_ID = 1 + max(int(x) for x in re.findall(rb'STRING (\d+)', wts))
changelog = f"""|cff22ff22[BK's] Gem TD {VERSION}|r - Changelog
Rebalance by {AUTHOR}, based on [BK's] Gem TD {OLD_VERSION} by Bryan K (Bryvx). All credit for the original map goes to Bryvx.

- Rebalance: no more one-tower wins. To beat Extreme you need most high-level towers, every aura type and the combined slates.
- Upgrade prices cut hard: Great gems {new_cost['h031']}, GOD Shadow {new_cost['h04Y']}, Atomic {new_cost['h04Z']} (were 1,000 / 6,000 / 12,000). Income stays low, so most of your gold goes to Gem Quality and Extra Chances and high-level towers come late.
- Upgraded towers are much weaker than before: damage is set by tower tier, critical strikes and auras are capped.
- Critical strikes capped at {CRIT_CAP_CHANCE:g}% chance and x{CRIT_CAP_MULT:g} damage.
- Damage auras capped at +20% to +50%, one per tower (Aura tower line keeps both). Different aura types still stack.
- Gold after each wave: {END_BONUS[0]} + {END_BONUS[1]} x level (was 5 + 2 x level).
- Levels {CALIB_FROM}-50: new HP curve, harder toward the end (level 50: {wave_rows[49]['new_hp']:,} HP, Extreme {wave_rows[49]['ext_new_hp']:,}). Armor up to 30, no more Divine armor.
- Gold from Elder Slate, Spell Slate and Lucky China Jade procs scaled to the new prices (x{K/100:g}).
- Extra Chances make good setups reliable, so late levels have up to +{CHANCE_BONUS*100:g}% more HP to match.
- Removed hidden +99,999 HP bonuses from the level 48-50 creeps (Phoenix had +300k, levels 49-50 had +600k).
- Boss COVID (damage test after level {LAST_WAVE}): {covid_old/1e9:.2f} billion HP -> {covid_new/1e6:,.0f} million HP. Same boss in Classic Mode. Classic Mode damage tests: {', '.join(f'{n} (after level {w}) {o:,} -> {h:,} HP' for n, w, o, h in classic_tests.values())}."""
changelog = changelog + f"""
- Combined slates scale with their stars (10 kills each): Elder Slate spell damage x{ELDER_STAR_GROWTH:g} per star (Thunder Clap {elder_dmg('A05X', 1):,} -> {elder_dmg('A05X', 11):,} at 10 stars), Wraith Slate flames x{WRAITH_STAR_GROWTH:g} per star ({int(AB['A02V'].get('Nic1', 1)):,} -> {int(AB['A02V'].get('Nic1', 11)):,} per stack). Viper Slate aura +5% to +50% with kills. Ancient Slate holds as before.
- Extreme levels 17-50: +{(EXT_HP_MULT-1)*100:g}% HP, and from level {LATE_FROM} another +{LATE_UP*100:g}% by level {LATE_TO}.
- NEW: {LAST_WAVE - 50} more levels, 51-{LAST_WAVE} ({', '.join(NEW_WAVES[w][0] for w in NEW_WAVES)}). Air every 4th level, bosses on {', '.join(str(w) for w in NEW_WAVES if 'boss' in NEW_WAVES[w][1])}. Level {LAST_WAVE}: {LAST['new_hp']:,} HP, Extreme {LAST['ext_new_hp']:,}, armor {LAST['new_armor']}. The final damage test now comes after level {LAST_WAVE}, in Classic Mode too (was level 42 there).
- Creeps now show their level (= wave number).
- Extreme level 20 (first Extreme air) and levels 48+: -{(1-EXT_NERF)*100:g}% HP. Extreme ground levels (except {', '.join(map(str, sorted(EXT_GROUND_SKIP)))}): +{(EXT_GROUND_UP-1)*100:g}% HP. Extreme air levels {', '.join(f'{w} -{(1-v)*100:g}%' for w, v in EXT_AIR_LATE.items())} more; Extreme level 32 raised to {EXT_HP_SET[32]:,} HP (was below level 24).
- Final towers deal at least as much as Secret gem (GOD Shadow and Serendibite were ~25-30% lower).
- Bloody Sovereign's Orb is now the final of the Ruby line and the only hero-attack final (1.8x vs small armor); it no longer upgrades to GOD Shadow (build that from Professional King).
- Atomic is the all-target gem: its gamma rays are replaced by the Opal line's MAX ability, attacking up to {ATOMIC_MAX_TARGETS} targets within 900 range at the same time.
- Universe: attack cooldown 0 -> 1.5 s with the normal damage rule (it kept v7.9's 8,000 damage at full attack speed); Extreme air levels 48+ -{(1-AIR_AFTER_UNIVERSE)*100:g}% HP to make up for the lost anti-air."""
# map description (lobby) and the in-game air-levels message
for old, new in ((b'50 lever, New gems', f'{LAST_WAVE} levels, New gems'.encode()),
                 (b'Boss after lv 50th is 2 000 000 000 hp', f'Boss after lv {LAST_WAVE}th is {covid_new:,.0f} hp'.encode())):
    assert wts.count(old) == 1, old
    wts = wts.replace(old, new)
air = b' , 40 , 44 , 48 )|r'
assert j.count(air) == 1, 'air levels message'
j = j.replace(air, b' , 40 , 44 , 48 , ' + ' , '.join(str(w) for w in NEW_WAVES if 'air' in NEW_WAVES[w][1]).encode() + b' )|r')
wts =wts.rstrip(b'\r\n') + f"\r\n\r\nSTRING {CHANGELOG_ID}\r\n{{\r\n{changelog}\r\n}}\r\n".replace('\n', '\r\n').replace('\r\r\n', '\r\n').encode('utf-8')
anchor = b'call CreateQuestBJ(0,"[BK\'s] Gem Tower Defense","TRIGSTR_3137"'
assert j.count(anchor) == 1, 'changelog anchor'
j = j.replace(anchor, f'call CreateQuestBJ(0,"[BK\'s] Gem Tower Defense","TRIGSTR_{CHANGELOG_ID}","ReplaceableTextures\\\\CommandButtons\\\\BTNSpellBookBLS.blp")\n'.encode() + anchor)
size = mpqpatch.patch(SRC, OUTMAP, {'war3map.j': j, 'war3map.w3u': U.dump(), 'war3map.w3a': A.dump(),
                                    'war3map.wts': wts}, header=(old_name, new_name))
open(os.path.join(HERE, 'rebal_war3map.j'), 'wb').write(j)

# ---------------- write sheet ----------------
def wcsv(name, rows):
    with open(os.path.join(OUTDIR, name), 'w', newline='', encoding='utf-8-sig') as fh:
        wr = csv.DictWriter(fh, fieldnames=list(rows[0])); wr.writeheader(); wr.writerows(rows)
wcsv('REBALANCE_TOWERS.csv', tower_rows); wcsv('REBALANCE_WAVES.csv', wave_rows)

import json
json.dump(dict(towers=tower_rows, waves=wave_rows,
               cum_old=cum_old, cum_new=cum_new, size=size), open(os.path.join(HERE, 'rebal.json'), 'w'), indent=1)
print('map', size, 'cum gold', cum_old, '->', cum_new)

import sheet
sheet.write(globals())
