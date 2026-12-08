"""Theorycraft simulator for Gem TD: plays whole games from the map data with a scripted player.

Model (deliberately simple, every number from the map unless listed in SETTINGS):
- Lane: creeps walk the real checkpoint route (lane.py) times MAZE_FACTOR (your maze makes it longer).
- Towers sit in the middle of the maze; a tower covers the stretch of path inside its range,
  estimated as DENSITY * pi * range^2 / CORRIDOR (capped at the whole path).
- Each tick every tower hits the creep furthest along inside its stretch (barrage/multishot towers
  also hit extra creeps). Damage = DPS (with crits) x damage auras x attack-speed auras x
  attack-type-vs-armor-type table x armor reduction (after armor shred).
- Auras: only the strongest of each buff group counts (that's how the map's auras stack).
- Slates burn their % of max HP per second (magic, ignores armor) inside their range.
- Slows: frost / poison / Uranium, stacked additively, floored at the map's MinUnitSpeed (220).
- Economy: bounty from kills + wave bonus (read from the script), Gem Quality -> Extra Chances
  research -> one Extra Chance per round (if the strategy uses them), lives topped up to 50 late,
  the rest buys tower upgrades greedily by power gained per gold.
- Unlocking a line (its free recipe gem / Perfect gem / combined slate): with Extra Chance on,
  each round succeeds with the real per-round odds x RECIPE_OK; otherwise NATURAL per round.
"""
import math, random, statistics, sys, os, collections, zlib
import data, lane

SETTINGS = dict(
    MAZE_FACTOR=2.0,    # real path length / straight-line checkpoint route
    DENSITY=0.45,       # share of the max possible path inside a tower's range (1.0 = perfect zigzag)
    SPREAD=0.25,        # towers placed within +-SPREAD/2 of the path around the kill point (0 = all on one point)
    CORRIDOR=256.0,     # distance between maze corridors (wall + path)
    DT=0.5,             # seconds per tick
    RECIPE_OK=0.75,     # chance the other recipe ingredients are already there when the chanced gem lands
    NATURAL=0.10,       # chance per round to complete some recipe without Extra Chance
    KEPT_GEM_CAP=30,    # free gems still on the board (the rest became rocks or ingredients)
    LIVES_FROM=20,      # from this wave keep lives topped up to 50 (10 gold each)
)
MIN_SPEED = 220.0
START_GOLD, START_LIVES, MAX_LIVES, LIFE_COST = 10, 15, 50, 10
QUALITY_LEVELS = [20 + 30 * k for k in range(8)]
RESEARCH_LEVELS = [50 + 25 * k for k in range(5)]
EXTRA_CHANCE = 175
DIFF_ARMOR = {'normal': -2, 'hard': 8, 'extreme': 12}
# expected DPS of the best of 5 gems by quality level (Chipped..Perfect table in the map, averaged)
GEM_DPS = [10, 18, 30, 45, 70]
QUALITY_ODDS = {0: [1, 0, 0, 0, 0], 1: [.7, .3, 0, 0, 0], 2: [.6, .3, .1, 0, 0], 3: [.5, .3, .2, 0, 0],
                4: [.4, .3, .2, .1, 0], 5: [.3, .3, .3, .1, 0], 6: [.2, .3, .3, .2, 0], 7: [.1, .3, .3, .3, 0],
                8: [0, .3, .3, .3, .1]}

# upgrade lines: (name, [tower ids along the line; the first one is free once unlocked])
LINES = {
    'Great Diamond': ['h00Y', 'h031'], 'Great Emerald': ['h00U', 'h032'], 'Great Ruby': ['h00T', 'h02Y'],
    'Great Sapphire': ['h00W', 'h02Z'], 'Great Topaz': ['e004', 'e005'],
    'Great Amethyst': ['h029', 'h02J', 'h02Q', 'h02X'],
    'Great Opal': ['h03X', 'h03Y', 'h03Z', 'h030'], 'Great Aquamarine': ['h03X', 'h03Y', 'h03Z', 'h03W'],
    'Aura Max': ['h029', 'h02J', 'h02Q', 'h02X', 'hatw', 'h050', 'h051'],
    'Hero Opal': ['h015', 'h02K', 'h059', 'h05A', 'h05F'],
    'Ultimate MAX': ['h014', 'h02R', 'h052', 'h04X', 'h053', 'h054', 'h055', 'h057'],
    'GOD Shadow': ['h017', 'h02P', 'n00H', 'h04Y'],
    'Secret gem': ['h017', 'h02P', 'h04T', 'h04W', 'h05C'],
    'Infinity Stone': ['h040', 'h041', 'h056', 'h04S'],
    'Atomic': ['h019', 'h02N', 'h04Z'],
    'Serendibite': ['h01B', 'h02W', 'h05D', 'h05G'],
    'Universe': ['h01N', 'h02V', 'h058', 'h05B'],
    'Bloody Orb': ['h01O', 'h02U', 'h05E'],
    'Stone of Life': ['h018', 'h02L', 'h035', 'h04A'],
    'Wraith Slate': ['n005'], 'Elder Slate': ['n00A'], 'Viper Slate': ['n00F'], 'Ancient Slate': ['n003'],
}
SLATES = ['Wraith Slate', 'Elder Slate', 'Viper Slate', 'Ancient Slate']
MAZES = {
    'focused kill zone': dict(DENSITY=0.8, SPREAD=0.0),    # tight zigzag around one point, every tower on it
    'average maze': dict(DENSITY=0.45, SPREAD=0.25),       # decent maze, towers spread along it
}
HOLDS = {'n002': (1.5, 2.0, 0), 'n003': (2.5, 2.5, 12)}     # Hold / Ancient Slate: hold s, cooldown s, armor -x while held
PERMA_SLOW = {'n001': 0.15}                                 # Slow Slate: permanent -15% move speed
COL = data.COL


class Spec:
    """Everything the simulator needs about one tower type."""
    def __init__(self, M, tid):
        o = M.UN[tid]; t = M.tower(tid); self.id = tid; self.name = data.clean(o.get('unam'))
        self.dps = t['dps'] if (o.orig != 'ncop' or True) else 0
        self.atk = t['atk'] if t['atk'] in M.dmg else 'normal'
        tg = str(o.get('ua1g', 0, '') or '')
        self.hits_air = not ('ground' in tg and 'air' not in tg)
        self.hits_ground = not ('air' in tg and 'ground' not in tg)
        self.range = max(t['range'] or 0, 100)
        self.dmg_aura, self.as_aura, self.shred, self.slow = {}, {}, {}, {}
        self.orb = 0; self.barrage = None; self.burn = None
        for c in M.abilities(o):
            a = M.AB[c]; buf = a.get('abuf', 1, '') or c
            if a.orig in ('ACac', 'AOac'):
                vals = [a.get('Cac1', l) for l in range(1, 12) if a.get('Cac1', l) is not None]
                if vals: self.dmg_aura[buf] = vals[len(vals) // 2]          # kill-scaled: mid level
            elif a.orig == 'SCae' and a.get('Oae2', 1):
                self.as_aura[buf] = a.get('Oae2', 1)
            elif a.orig == 'AHad' and (a.get('Had1', 1) or 0) < 0:
                tgt = str(a.get('atar', 1, '') or '')
                self.shred[buf] = (-a.get('Had1', 1), a.get('aare', 1, 900.0),
                                   'ground' in tgt or 'air' not in tgt, 'air' in tgt or 'ground' not in tgt)
            elif a.orig == 'AIcb':
                self.orb = max(self.orb, a.get('Iarp', 1, 5) or 5)
            elif a.orig == 'Afra':
                self.slow['frost'] = 0.25
            elif a.orig == 'Aspo':
                self.slow['poison'] = a.get('Spo2', 1, 0.25) or 0.25
            elif a.orig == 'AUau' and (a.get('Uau1', 1) or 0) < 0:
                self.slow['uranium'] = -a.get('Uau1', 1)
            elif a.orig == 'Aroc':
                n = a.get('Efk3', 1, 3) or 3; d = a.get('Efk1', 1, 0) or 0
                cd = max(a.get('acdn', 1, 1.0) or 1.0, 0.2)
                if d: self.barrage = (int(n), d / cd)
        if tid in M.slate_pct:
            self.burn = tuple(M.slate_pct[tid])


class Sim:
    def __init__(self, label, path, settings=None):
        self.S = dict(SETTINGS, **(settings or {}))
        self.M = data.Map(label, path)
        j = lane.load(path)
        _, _, straight, _ = lane.route(j)
        self.straight = self.route_length(j)
        self.L = self.straight * self.S['MAZE_FACTOR']
        self.specs = {}
        # basic gem DPS by (type, quality 0..4), straight from the map
        quals = ['Chipped ', 'Flawed ', '', 'Flawless ', 'Perfect ']
        types = ['Amethyst', 'Aquamarine', 'Diamond', 'Emerald', 'Opal', 'Ruby', 'Sapphire', 'Topaz']
        byname = {data.clean(o.get('unam')): o.id for o in self.M.U.all() if o.orig in ('hgtw', 'hctw', 'ensh')}
        self.gem = {(t, q): self.spec(byname[quals[q] + t]) for t in types for q in range(5)}
        self.types = types

    def keep_gem(self, rnd, odds):
        """Place 5 random gems, combine pairs (2 same -> +1 quality, 4 same -> +2), keep the best."""
        drawn = [(rnd.choice(self.types), rnd.choices(range(5), odds)[0]) for _ in range(5)]
        cands = list(drawn)
        for g, c in collections.Counter(drawn).items():
            if c >= 4: cands.append((g[0], min(4, g[1] + 2)))
            elif c >= 2: cands.append((g[0], min(4, g[1] + 1)))
        return max(cands, key=lambda g: self.gem[g].dps)

    def route_length(self, j):
        # dr -> zx -> Zx -> vo -> eo -> xo -> oo -> ro -> Rr (player 1); see lane.py
        import re
        rects = {k: tuple(float(x) for x in v) for k, *v in
                 re.findall(r'set (\w+)=Rect\((-?[\d.]+),(-?[\d.]+),(-?[\d.]+),(-?[\d.]+)\)', j)}
        pts = [((rects[r][0] + rects[r][2]) / 2, (rects[r][1] + rects[r][3]) / 2)
               for r in ('dr', 'zx', 'Zx', 'vo', 'eo', 'xo', 'oo', 'ro', 'Rr')]
        return sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))

    def spec(self, tid):
        if tid not in self.specs:
            self.specs[tid] = Spec(self.M, tid)
        return self.specs[tid]

    def cover(self, rng, off=0.0):
        c = min(self.L, self.S['DENSITY'] * math.pi * rng * rng / self.S['CORRIDOR'])
        mid = self.L / 2 + off
        return (mid - c / 2, mid + c / 2)

    def offset(self, tid, k):
        """Where along the path this tower sits, relative to the kill point (stable per game)."""
        if not self.S['SPREAD']:
            return 0.0
        r = random.Random(zlib.crc32(f'{self.game_seed}:{tid}:{k}'.encode()))
        return (r.random() - 0.5) * self.S['SPREAD'] * self.L

    # ------------------------------------------------------------------ one wave
    def wave(self, w, mode, board, gems):
        M = self.M
        uid = M.extreme[w] if (mode == 'extreme' and w in M.extreme) else M.normal[w]
        cr = M.creep(uid)
        towers = [self.spec(t) for t in board]
        # auras: strongest per buff group
        dmg_mult = 1 + sum(max(v) for v in self.group(towers, 'dmg_aura').values())
        as_mult = 1 + sum(max(v) for v in self.group(towers, 'as_aura').values())
        tmult = dmg_mult * as_mult
        diff = DIFF_ARMOR[mode]
        # shooters: (interval, dps, atk, air, ground, barrage)
        seen = collections.Counter(); offs = []
        for s in towers:
            offs.append(self.offset(s.id, seen[s.id])); seen[s.id] += 1
        shooters = []
        for s, o in zip(towers, offs):
            if s.dps or s.barrage:
                shooters.append((self.cover(s.range, o), s.dps * tmult, s.atk, s.hits_air, s.hits_ground,
                                 (s.barrage[0], s.barrage[1] * tmult) if s.barrage else None))
        if gems:
            shooters.append((self.cover(800), gems * tmult, 'pierce', True, True, None))
        burns = [(self.cover(s.burn[1], o), s.burn[0]) for s, o in zip(towers, offs) if s.burn]
        shreds = collections.defaultdict(list)
        for s, o in zip(towers, offs):
            for buf, (v, rng, gnd, air) in s.shred.items():
                if (cr['air'] and air) or (not cr['air'] and gnd):
                    shreds[buf].append((self.cover(rng, o), v))
        orbs = [(self.cover(s.range, o), s.orb) for s, o in zip(towers, offs) if s.orb]
        slows = collections.defaultdict(list)
        for s, o in zip(towers, offs):
            for k, v in s.slow.items():
                slows[k].append((self.cover(s.range if k != 'uranium' else 500, o), v))
        # slates that sit on the path: holds grab one creep at a time, Slow Slate slows for good
        holds = [[self.L / 2 + o, *HOLDS[s.id], -1.0] for s, o in zip(towers, offs) if s.id in HOLDS and not cr['air']]
        perma = [(self.L / 2 + o, PERMA_SLOW[s.id]) for s, o in zip(towers, offs) if s.id in PERMA_SLOW]
        core = [iv for iv, *_ in shooters] + [iv for iv, _ in burns]
        if not core:
            return 10, 0
        c_lo, c_hi = min(a for a, b in core), max(b for a, b in core)

        def at(pos, lst):
            return [v for (a, b), v in lst if a <= pos <= b]

        def armor_at(pos, i=None):
            ar = cr['armor'] + diff - (held_armor[i] if i is not None and t < frozen[i] else 0)
            for buf, lst in shreds.items():
                vs = at(pos, lst)
                if vs: ar -= max(vs)
            ob = at(pos, orbs)
            if ob: ar -= max(ob)
            return ar

        def speed_at(pos):
            sl = 0.0
            for k, lst in slows.items():
                vs = at(pos, lst)
                if vs: sl += max(vs)
            v = cr['speed'] * (1 - sl)
            return max(v, min(MIN_SPEED, cr['speed']))

        def red(ar):
            return 0.06 * ar / (1 + 0.06 * ar) if ar >= 0 else -(1 - 0.94 ** -ar)

        col = COL.get(cr['armt'], 7)
        dt = self.S['DT']
        hp = [float(cr['hp'])] * 10
        pos = [-(cr['speed'] * 1.5 * i) for i in range(10)]   # spawned 1.5 s apart
        alive = [True] * 10
        frozen = [0.0] * 10; held_armor = [0] * 10; slowmul = [1.0] * 10
        leaks = kills = 0
        t = 0.0
        while any(alive):
            # fast-forward while nobody is inside the defended stretch
            live = [i for i in range(10) if alive[i]]
            lead = max(pos[i] for i in live)
            if lead < c_lo:
                jump = (c_lo - lead) / cr['speed']
                for i in live: pos[i] += cr['speed'] * jump
                t += jump
            # damage
            for (a, b), dps, atk, air, gnd, bar in shooters:
                if (cr['air'] and not air) or (not cr['air'] and not gnd):
                    continue
                inside = [i for i in live if a <= pos[i] <= b and hp[i] > 0]
                if not inside:
                    continue
                inside.sort(key=lambda i: -pos[i])
                f = M.dmg[atk][col]
                i = inside[0]
                hp[i] -= dps * dt * f * (1 - red(armor_at(pos[i], i)))
                if bar:
                    for k in inside[1:1 + bar[0]]:
                        hp[k] -= bar[1] * dt * f * (1 - red(armor_at(pos[k], k)))
            for (a, b), pct in burns:
                for i in live:
                    if a <= pos[i] <= b:
                        hp[i] -= cr['hp'] * pct * dt * M.dmg['spells'][col]
            # move, resolve deaths and leaks
            for i in live:
                if hp[i] <= 0:
                    alive[i] = False; kills += 1
                    continue
                if t < frozen[i]:
                    continue
                old = pos[i]
                v = speed_at(pos[i]) * slowmul[i]
                pos[i] += max(v, min(MIN_SPEED, cr['speed'])) * dt
                for h in holds:            # [point, hold, cooldown, armor, busy_until]
                    if old < h[0] <= pos[i] and t >= h[4]:
                        frozen[i] = t + h[1]; held_armor[i] = h[3]; h[4] = t + h[1] + h[2]
                for p, sl in perma:
                    if old < p <= pos[i]:
                        slowmul[i] *= 1 - sl
                if pos[i] > c_hi:          # past every tower: it will reach the mine
                    alive[i] = False; leaks += 1
            t += dt
            if t > 600:
                break
        return leaks, kills

    @staticmethod
    def group(towers, attr):
        g = collections.defaultdict(list)
        for s in towers:
            for buf, v in getattr(s, attr).items():
                g[buf].append(v)
        return g

    # ------------------------------------------------------------------ whole game
    def power(self, board, w, mode):
        """Rough board strength for the greedy buyer (same aura rules as the wave sim)."""
        towers = [self.spec(t) for t in board]
        dmg = 1 + sum(max(v) for v in self.group(towers, 'dmg_aura').values())
        asp = 1 + sum(max(v) for v in self.group(towers, 'as_aura').values())
        shred = sum(max(v[0] for v in vs) for vs in self.group(towers, 'shred').values()) + max([s.orb for s in towers] + [0])
        uid = self.M.normal[w]; ar = self.M.creep(uid)['armor'] + DIFF_ARMOR[mode] - shred
        armor = 1 / (1 + 0.06 * ar) if ar >= 0 else 2 - 0.94 ** -ar
        raw = 0.0
        for s in towers:
            cov = (self.cover(s.range)[1] - self.cover(s.range)[0]) / self.L
            raw += (s.dps + (s.barrage[0] * s.barrage[1] if s.barrage else 0)) * cov
            if s.burn:
                raw += s.burn[0] * self.M.creep(uid)['hp'] * 10 * (self.cover(s.burn[1])[1] - self.cover(s.burn[1])[0]) / self.L
        return raw * dmg * asp * armor

    def play(self, mode, strategy, seed=0, log=False):
        rnd = random.Random(seed); self.game_seed = seed
        M = self.M
        lines = {k: v for k, v in LINES.items() if k in strategy['lines']}
        order = list(strategy['lines'])
        unlocked, step = set(), {k: -1 for k in lines}
        gold, lives = START_GOLD, START_LIVES
        q = list(QUALITY_LEVELS); r = list(RESEARCH_LEVELS)
        kept = []
        hist = []
        for w in range(1, 51):
            # ---- sinks
            while q and gold >= q[0]:
                gold -= q.pop(0)
            chance = False
            if not q and strategy.get('chances', True):
                while r and gold >= r[0] + EXTRA_CHANCE:
                    gold -= r.pop(0)
                if gold >= EXTRA_CHANCE and any(k not in unlocked for k in order):
                    gold -= EXTRA_CHANCE; chance = True
            # ---- gems: keep the best of 5, unlock lines
            qual = len(QUALITY_LEVELS) - len(q)
            odds = QUALITY_ODDS[qual]
            kept.append(self.gem[self.keep_gem(rnd, odds)].id)
            kept = sorted(kept, key=lambda t: -self.spec(t).dps)[:self.S['KEPT_GEM_CAP']]
            locked = [k for k in order if k not in unlocked]
            if locked and w >= 2:
                lvl = len(RESEARCH_LEVELS) - len(r)
                p = 1 - (1 - (3 + lvl) / (83 + lvl)) ** 5
                if chance and rnd.random() < p * self.S['RECIPE_OK']:
                    unlocked.add(locked[0])
                elif rnd.random() < self.S['NATURAL']:
                    unlocked.add(rnd.choice(locked))
                for k in list(unlocked):
                    if step[k] < 0: step[k] = 0
            # ---- lives
            target = MAX_LIVES if w >= self.S['LIVES_FROM'] else START_LIVES
            while lives < target and gold >= LIFE_COST:
                if True:
                    gold -= LIFE_COST; lives += 1
            # ---- buy upgrades greedily
            while True:
                board = [lines[k][step[k]] for k in lines if step[k] >= 0]
                base = self.power(board, w, mode)
                best_k, best_v = None, 0
                for k in lines:
                    if step[k] < 0 or step[k] + 1 >= len(lines[k]):
                        continue
                    nxt = lines[k][step[k] + 1]; cost = M.cost(nxt)
                    if cost > gold:
                        continue
                    trial = [lines[x][step[x] + (1 if x == k else 0)] for x in lines if step[x] >= 0]
                    v = (self.power(trial, w, mode) - base) / max(cost, 1)
                    if strategy.get('rush') and k == strategy['rush']:
                        v += 1e9
                    if v > best_v:
                        best_k, best_v = k, v
                if best_k is None:
                    break
                step[best_k] += 1; gold -= M.cost(lines[best_k][step[best_k]])
            # ---- the wave
            board = [lines[k][step[k]] for k in lines if step[k] >= 0]
            leaks, kills = self.wave(w, mode, board + kept, 0)
            uid = M.extreme[w] if (mode == 'extreme' and w in M.extreme) else M.normal[w]
            cr = M.creep(uid)
            lives -= leaks * cr['lives']
            gold += kills * cr['bounty'] + M.end_bonus[0] + M.end_bonus[1] * w
            hist.append(dict(wave=w, leaks=leaks, lives=lives, gold=gold, towers=len(board),
                             top=sorted((self.spec(t).name for t in board), key=lambda s: s)[:0]))
            if log:
                names = [self.spec(t).name for t in board]
                print(f'  w{w:2} leaks {leaks:2} lives {lives:3} gold {gold:7.0f} towers {len(board):2} | {", ".join(names)[:150]}')
            if lives <= 0:
                return dict(won=False, died_at=w, hist=hist, board=board)
        return dict(won=True, died_at=None, hist=hist, board=board, lives=lives)


STRATEGIES = {
    'full board (Extra Chance every round)': dict(lines=list(LINES), chances=True),
    'same plan, no Extra Chances': dict(lines=list(LINES), chances=False),
    'no combined slates': dict(lines=[k for k in LINES if k not in SLATES], chances=True),
    'Great gems + 2 top lines only': dict(lines=['Great Diamond', 'Great Emerald', 'Great Ruby', 'Great Sapphire',
                                                 'Great Topaz', 'Great Opal', 'Hero Opal', 'Ultimate MAX'], chances=True),
    'rush one god tower (Ultimate MAX)': dict(lines=['Ultimate MAX'], chances=True, rush='Ultimate MAX'),
    'rush one god tower (Atomic)': dict(lines=['Atomic'], chances=True, rush='Atomic'),
}


def run(label, path, modes=('normal', 'extreme'), seeds=20, settings=None, strategies=None):
    sim = Sim(label, path, settings)
    out = {}
    for name, st in (strategies or STRATEGIES).items():
        for mode in modes:
            res = [sim.play(mode, st, seed=s) for s in range(seeds)]
            won = sum(r['won'] for r in res)
            died = [r['died_at'] for r in res if not r['won']]
            out[(name, mode)] = dict(win=won / seeds, died=statistics.median(died) if died else None,
                                     died_range=(min(died), max(died)) if died else None)
    return sim, out


if __name__ == '__main__':
    label = sys.argv[1] if len(sys.argv) > 1 else 'v8.7'
    path = os.path.join(data.DIR, f"[BK's] Gem TD {label}.w3x")
    sim, out = run(label, path, seeds=int(sys.argv[2]) if len(sys.argv) > 2 else 10)
    print(f'{label}: path {sim.L:,.0f} (straight {sim.straight:,.0f} x maze {sim.S["MAZE_FACTOR"]})')
    for (name, mode), r in out.items():
        print(f'  {name:42} {mode:8} win {r["win"]*100:5.0f}%  median death wave {r["died"]}  range {r["died_range"]}')
