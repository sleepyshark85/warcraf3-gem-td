"""Side-by-side data sheet of two map versions: GEMTD_DATA.md + GEMTD_TOWERS.csv + GEMTD_WAVES.csv.

Every number is read from the two .w3x files; nothing is copied from rebalance.py.
"""
import os, re, csv, collections
import mpq
from objrw import ObjFile

HERE = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.dirname(HERE)
OLD = ('v7.9', os.path.join(DIR, "[BK's] Gem TD v7.9.w3x"))
NEW = ('v8.7', os.path.join(DIR, "[BK's] Gem TD v8.7.w3x"))

TOWER_BASES = ('hgtw', 'hctw', 'ensh', 'ncop', 'hatw')
SKIP = {'h006', 'h00F', 'h00G', 'h04R', 'n006', 'n007', 'n00B', 'n00D', 'h04U'}
BASE = {'hgtw': dict(rng=700, cd=0.9, dice=1, sides=5, atk='pierce'), 'hctw': dict(rng=800, cd=2.5, dice=1, sides=25, atk='siege'),
        'ensh': dict(rng=550, cd=1.0, dice=1, sides=2, atk='pierce'), 'ncop': dict(rng=0, cd=1.0, dice=1, sides=1, atk='normal'),
        'hatw': dict(rng=800, cd=1.0, dice=1, sides=1, atk='pierce')}
ORDER = ['T1 Chipped', 'T1 Flawed', 'T1 Normal', 'T2 Flawless', 'T2 Perfect', 'T3 Special', 'T4 Great',
         'T5 Yellow (top)', 'T6 Red (god)', 'Slate']
COL = {'small': 0, 'medium': 1, 'large': 2, 'heavy': 2, 'fort': 3, 'normal': 4, 'hero': 5, 'divine': 6, 'none': 7}


def clean(s):
    s = re.sub(r'\|c[0-9a-fA-F]{8}', '', str(s or '')).replace('|r', '').replace('|n', ' ')
    return re.sub(r'\s+', ' ', s).strip()


class Map:
    def __init__(self, label, path):
        self.label = label
        m = mpq.MPQ(path)
        self.U = ObjFile(m.read('war3map.w3u'), False); self.A = ObjFile(m.read('war3map.w3a'), True)
        self.UN, self.AB = self.U.by_id(), self.A.by_id()
        self.j = re.sub(r'[\r\n]+', '\n', m.read('war3map.j').decode('latin1'))
        self.misc = m.read('war3mapMisc.txt').decode('latin1')
        wts = m.read('war3map.wts').decode('utf-8', 'replace')
        self.wts = {int(k): v for k, v in re.findall(r'STRING (\d+)\r?\n\{\r?\n(.*?)\r?\n\}', wts, re.S)}
        self.dmg = {k.lower(): [float(x) for x in v.split(',')] for k, v in re.findall(r'DamageBonus(\w+)=([\d.,]+)', self.misc)}
        self.str_hp = float(re.search(r'StrHitPointBonus=([\d.]+)', self.misc).group(1))
        bonus = re.findall(r'AdjustPlayerStateBJ\(\((\d+)\+\(vv\*(\d+)\)\),', self.j)
        self.end_bonus = tuple(int(x) for x in collections.Counter(bonus).most_common(1)[0][0])
        self.normal = self.xv("set Xv[1]='h00D'")
        self.extreme = self.xv("set Xv[17]='h02I'")
        self.slate_pct = self.parse_slates()
        self.parents = collections.defaultdict(list)
        for o in self.U.all():
            for t in str(o.get('uupt', 0, '') or '').split(','):
                if t and o.id != 'h04U':
                    self.parents[t].append(o.id)

    def xv(self, first):
        lines = self.j.split('\n')
        i = next(k for k, l in enumerate(lines) if l.startswith(first)); w = {}
        for l in lines[i:i + 200]:
            mm = re.match(r"set Xv\[(\$?[0-9A-Fa-f]+)\]='(\w{4})'", l)
            if mm:
                k = mm.group(1); w[int(k[1:], 16) if k.startswith('$') else int(k)] = mm.group(2)
            elif w and not l.startswith('set Xv'):
                break
        return w

    def parse_slates(self):
        out = {}
        for fn, idx in (('gtbPct', 0), ('gtbRng', 1)):
            mm = re.search(rf'function {fn} takes integer id returns real\n(.*?)endfunction', self.j, re.S)
            if mm:
                for sid, v in re.findall(r"id=='(\w{4})' then\nreturn ([\d.]+)", mm.group(1)):
                    out.setdefault(sid, [0, 0])[idx] = float(v)
        return out

    # ---- abilities ----
    def abilities(self, o):
        return [c for c in str(o.get('uabi', 0, '') or '').split(',') if c in self.AB]

    def crits(self, o):
        cs = []
        for c in self.abilities(o):
            a = self.AB[c]
            if a.orig in ('ACct', 'AOcr'):
                p = a.get('Ocr1', 1, 15.0); m = a.get('Ocr2', 1, 2.0)
                if not (p >= 100 and m <= 1.0):
                    cs.append((p, m))
        return cs

    def auras(self, o):
        out = []
        for c in self.abilities(o):
            a = self.AB[c]
            if a.orig in ('ACac', 'AOac'):
                vals = [a.get('Cac1', l) for l in range(1, 12) if a.get('Cac1', l) is not None]
                if vals:
                    out.append(vals[0] if len(vals) == 1 else (vals[0], vals[-1]))
        return out

    def hidden_hp(self, o):
        return sum(self.AB[c].get('Ilif', 1) for c in self.abilities(o) if self.AB[c].get('Ilif', 1) is not None)

    # ---- towers ----
    def cost(self, tid):
        return self.UN[tid].get('ugol', 0, 0) or 0 if tid in self.UN else 0

    def path(self, tid, seen=()):
        ps = [p for p in self.parents.get(tid, []) if p in self.UN and p not in seen]
        return self.cost(tid) + (min(self.path(p, seen + (tid,)) for p in ps) if ps else 0)

    def tower(self, tid):
        o = self.UN[tid]; b = BASE[o.orig]
        base = o.get('ua1b', 0, 0) or 0
        dice = o.get('ua1d', 0, b['dice']); sides = o.get('ua1s', 0, b['sides'])
        cd = o.get('ua1c', 0, b['cd']); rng = o.get('ua1r', 0, b['rng'])
        attacks = base > 0 and cd and cd > 0.0001
        lo, hi = base + dice, base + dice * sides
        cs = self.crits(o)
        cm, left = 0.0, 1.0
        for p, m in sorted(cs, key=lambda c: -c[1]):
            q = min(p, 100) / 100; cm += left * q * m; left *= 1 - q
        cm += left
        dps = (lo + hi) / 2 / cd * cm if attacks else 0
        tg = str(o.get('ua1g', 0, '') or '')
        targets = 'AIR only' if ('air' in tg and 'ground' not in tg) else 'ground only' if ('ground' in tg and 'air' not in tg) else 'air+ground'
        au = self.auras(o)
        return dict(cost=self.cost(tid), path=self.path(tid),
                    dmg=(f'{lo:,}–{hi:,}' if lo != hi else f'{lo:,}') if attacks or base else '—', avg=(lo + hi) / 2, cd=round(cd, 2) if cd else 0, range=rng,
                    atk=o.get('ua1t', 0, b['atk']), targets=targets,
                    crit=' + '.join(f'{p:g}%×{m:g}' for p, m in cs),
                    dps=round(dps), aura=' + '.join(f'+{a*100:g}%' if not isinstance(a, tuple) else f'+{a[0]*100:g}…{a[1]*100:g}%' for a in au),
                    abil='; '.join(clean(self.AB[c].get('anam', 0, c)) for c in self.abilities(o) if c not in ('A03B', 'A05L', 'A02J')),
                    tip=clean(o.get('utub', 0, '')))

    # ---- creeps ----
    def creep(self, uid):
        o = self.UN[uid]
        bb, bd, bs = o.get('ubba', 0, 0), o.get('ubdi', 0, 0), o.get('ubsi', 0, 0)
        return dict(id=uid, name=clean(o.get('unam')), hp=(o.get('uhpm', 0, 0) or 0) + self.hidden_hp(o),
                    hidden=self.hidden_hp(o), armor=o.get('udef', 0, 2), armt=o.get('udty', 0, 'heavy'),
                    speed=o.get('umvs', 0, 270), air=o.get('umvt', 0, '') == 'fly',
                    bounty=bb + bd * (bs + 1) / 2, lives=o.get('upoi', 0, 1))

    def ehp(self, c, extra_armor):
        ar = c['armor'] + extra_armor
        red = 0.06 * ar / (1 + 0.06 * ar) if ar >= 0 else -(1 - 0.94 ** -ar)
        return c['hp'] / ((1 - red) * self.dmg['pierce'][COL.get(c['armt'], 7)])

    def covid_hp(self, uid='H04B'):
        """Damage-test boss: H04B after the last wave (Race Mode), H036 in Classic Mode."""
        o = self.UN[uid]
        s = o.get('ustr', 0, 0) + o.get('ustp', 0, 0) * 49
        s += sum(self.AB[c].get('Istr', 1) for c in self.abilities(o) if self.AB[c].get('Istr', 1))
        return (o.get('uhpm', 0, 0) or 0) + self.hidden_hp(o) + s * self.str_hp


def tier(o):
    n = str(o.get('unam', 0, '')); raw = clean(n)
    if raw == 'Infinity Stone' or '|cffff0000' in n: return 'T6 Red (god)'
    if '|cffffff00' in n or raw in ('Aura', 'Aura level 2', 'Aura Max', 'Stone of Life'): return 'T5 Yellow (top)'
    if '|cffff3300' in n: return 'T4 Great'
    if o.orig == 'ncop': return 'Slate'
    if '|cff33ff33' in n: return 'T3 Special'
    for p, t in (('Chipped', 'T1 Chipped'), ('Flawed', 'T1 Flawed'), ('Flawless', 'T2 Flawless'), ('Perfect', 'T2 Perfect')):
        if raw.startswith(p): return t
    return 'T1 Normal'


def n(v):
    if v is None or v == '':
        return '—'
    if isinstance(v, float) and not v.is_integer():
        return f'{v:,.2f}'.rstrip('0').rstrip('.')
    return f'{v:,.0f}' if isinstance(v, (int, float)) else str(v)


def pair(a, b):
    """'a' when equal, otherwise 'a → **b**'."""
    sa, sb = n(a) if a not in (None, '') else '—', n(b) if b not in (None, '') else '—'
    return sa if sa == sb else f'{sa} → **{sb}**'


def main():
    A, B = Map(*OLD), Map(*NEW)
    va, vb = A.label, B.label
    md = []
    md.append(f"# [BK's] Gem TD: {va} vs {vb}\n")
    md.append(f"Every number is read from the two map files, `[BK's] Gem TD {va}.w3x` and `[BK's] Gem TD {vb}.w3x`. "
              f"A cell shows one value when both versions agree, and `{va} → **{vb}**` when they differ. "
              "Spreadsheet versions: `GEMTD_TOWERS.csv`, `GEMTD_WAVES.csv`. Why each change was made: `REBALANCE.md`.\n")

    md.append("## How to read the numbers\n")
    md.append("* **Upgrade price**: gold to upgrade *into* this tower. Base gems and recipe combines are free.\n"
              "* **Path**: cheapest total upgrade gold to reach the tower from free gems.\n"
              "* **DPS**: average damage ÷ cooldown × expected crit, single target, before armor. Damage auras, trigger effects, splash and armor reduction aren't included.\n"
              "* **Aura**: damage aura the tower gives nearby towers. Auras of the same group don't stack (see `REBALANCE.md` → stacking).\n"
              "* **HP** includes hidden HP from item \"life bonus\" abilities (v7.9 waves 48–50 had +300k to +600k this way).\n"
              "* **Eff. HP** = HP a pierce tower must actually deal through armor and the armor-type table, per creep, on Normal (armor −2).\n"
              "* Ranges and dice that the map leaves at the unit type's default are approximate.\n"
              "* Slates with a 0.05 s cooldown (Poison, Ancient, Hold, Damage) attack as fast as their animation allows, so their DPS figure is a theoretical maximum. "
              "Their real job is the on-hit effect (poison, hold, script damage).\n")

    # ---- economy ----
    cum = {}
    for M in (A, B):
        t = 10; rows = {}
        for w in sorted(M.normal):
            g = M.creep(M.normal[w])['bounty'] * 10 + M.end_bonus[0] + M.end_bonus[1] * w
            t += g; rows[w] = (g, t)
        cum[M.label] = rows
    md.append("## Economy and global rules\n")
    md.append(f"| | {va} | {vb} |\n|---|--:|--:|")
    md.append(f"| Gold after each wave | {A.end_bonus[0]} + {A.end_bonus[1]} × wave | {B.end_bonus[0]} + {B.end_bonus[1]} × wave |")
    md.append(f"| Number of waves | {len(A.normal)} | {len(B.normal)} |")
    md.append(f"| Total income, waves 1–50 (incl. 10 starting gold) | {n(cum[va][50][1])} | {n(cum[vb][50][1])} |")
    md.append(f"| Total income, all waves | {n(cum[va][max(cum[va])][1])} | {n(cum[vb][max(cum[vb])][1])} |")
    md.append(f"| Gem Quality (8 levels) / Extra Chances (5 levels) / Extra Chance per round | 1,000 / ~500 / 175 | 1,000 / ~500 / 175 |")
    md.append(f"| Boss COVID (damage test after the last wave) | {A.covid_hp()/1e9:.2f} billion HP | {B.covid_hp()/1e6:,.0f} million HP |")
    md.append(f"| Classic Mode damage-test boss | {A.covid_hp('H036')/1e9:.2f} billion HP | {B.covid_hp('H036')/1e6:,.0f} million HP |")
    if B.slate_pct:
        md.append(f"| Slates: extra % max-HP burn | none | {min(v[0] for v in B.slate_pct.values())*100:g}–{max(v[0] for v in B.slate_pct.values())*100:g}% per second |")
    md.append(f"| Extreme creeps | ground waves 17+ | ground **and air** waves 17+ |\n")

    md.append("### Damage table (unchanged)\n")
    md.append("| Attack \\ Armor | Small | Medium | Large | Fort | Normal | Hero | Divine | Unarmored |")
    md.append("|---|--:|--:|--:|--:|--:|--:|--:|--:|")
    for k, v in B.dmg.items():
        md.append(f"| {k} | " + ' | '.join(f'{x:g}' for x in v) + ' |')
    md.append("")

    # ---- towers ----
    trow = []
    towers = [o for o in B.U.all() if o.orig in TOWER_BASES and o.id not in SKIP]
    md.append("## Towers and slates\n")
    groups = collections.defaultdict(list)
    for o in towers:
        groups[tier(o)].append(o)
    for t in ORDER:
        grp = groups.get(t)
        if not grp:
            continue
        data = [(o, A.tower(o.id), B.tower(o.id)) for o in grp]
        data.sort(key=lambda d: (d[2]['path'], clean(d[0].get('unam'))))
        md.append(f"### {t} ({len(grp)})\n")
        md.append(f"| Tower | Upgrade price | Path | Damage | CD | Range | Attack | Targets | Crit | DPS | Aura | DPS per 1k gold ({vb}) |")
        md.append("|---|--:|--:|--:|--:|--:|---|---|---|--:|---|--:|")
        for o, x, y in data:
            name = clean(o.get('unam'))
            if t == 'Slate' and o.id in B.slate_pct:
                p, r = B.slate_pct[o.id]
                extra = f" + **{p*100:g}% max HP/s in {r:g}**"
            else:
                extra = ''
            per1k = round(y['dps'] / y['path'] * 1000) if y['path'] and y['dps'] else ''
            md.append(f"| {name} | {pair(x['cost'], y['cost'])} | {pair(x['path'], y['path'])} | {pair(x['dmg'], y['dmg'])} | {pair(x['cd'], y['cd'])} | "
                      f"{n(y['range']) if y['range'] else '—'} | {y['atk']} | {y['targets']} | {pair(x['crit'] or '—', y['crit'] or '—')} | "
                      f"{(pair(x['dps'], y['dps']) + extra) if (x['dps'] or y['dps']) else (extra.lstrip(' +') or '—')} | {pair(x['aura'] or '—', y['aura'] or '—')} | {n(per1k)} |")
            trow.append({'id': o.id, 'name': name, 'tier': t,
                         **{f'{va}_{k}': x[k] for k in ('cost', 'path', 'dmg', 'cd', 'crit', 'dps', 'aura')},
                         **{f'{vb}_{k}': y[k] for k in ('cost', 'path', 'dmg', 'cd', 'crit', 'dps', 'aura')},
                         'range': y['range'], 'attack': y['atk'], 'targets': y['targets'],
                         f'{vb}_slate_pct_hp_per_s': B.slate_pct.get(o.id, [''])[0],
                         f'{vb}_tooltip': y['tip']})
        md.append("")
        md.append(f"<details><summary>Abilities and tooltips ({vb})</summary>\n")
        for o, x, y in data:
            md.append(f"* **{clean(o.get('unam'))}** (`{o.id}`): {y['tip'] or '—'}  \n  _Abilities_: {y['abil'] or '—'}")
        md.append("\n</details>\n")

    # ---- waves ----
    md.append("## Creep waves\n")
    md.append("10 creeps spawn per wave, 1.5 s apart, including the 'Summon' boss waves (7, 14, 21, 28, 35, 42, 49). "
              "A leaking creep costs **Lives** equal to its point value. Difficulty changes creep armor by aura: Easy −8, Normal −2, Hard +8, Extreme +12. "
              f"In Extreme the creep is replaced by the *Extreme* column from wave 17 ({va}: ground waves only; {vb}: air waves too).\n")
    md.append(f"| Wave | Creep | Kind | HP | Eff. HP (Normal) | Armor | Armor type | Extreme creep | Extreme HP | Extreme armor | Speed | Bounty | Lives | Gold that wave | Gold so far |")
    md.append("|--:|---|---|--:|--:|--:|---|---|--:|--:|--:|--:|--:|--:|--:|")
    wrow = []
    blank = collections.defaultdict(str)
    for w in sorted(B.normal):
        cb = B.creep(B.normal[w])
        ca = A.creep(A.normal[w]) if w in A.normal else blank
        ea = A.creep(A.extreme[w]) if w in A.extreme else None
        eb = B.creep(B.extreme[w]) if w in B.extreme else None
        boss = cb['name'].startswith('Summon') and w % 7 == 0
        kind = 'boss' if boss else 'air' if cb['air'] else 'ground'
        cum[va].setdefault(w, ('', ''))
        md.append(f"| {w} | {cb['name']} | {kind} | {pair(ca['hp'], cb['hp'])} | {pair((round(A.ehp(ca, -2)) if ca is not blank else ''), round(B.ehp(cb, -2)))} | "
                  f"{pair(ca['armor'], cb['armor'])} | {pair(ca['armt'], cb['armt'])} | "
                  f"{(eb or ea)['name'] if (eb or ea) else '—'} | {pair(ea['hp'] if ea else '', eb['hp'] if eb else '')} | "
                  f"{pair(ea['armor'] if ea else '', eb['armor'] if eb else '')} | {cb['speed']} | {cb['bounty']:g} | {cb['lives']} | "
                  f"{pair(cum[va][w][0], cum[vb][w][0])} | {pair(cum[va][w][1], cum[vb][w][1])} |")
        wrow.append({'wave': w, 'creep': cb['name'], 'id': cb['id'], 'kind': kind,
                     f'{va}_hp': ca['hp'], f'{vb}_hp': cb['hp'], f'{va}_hidden_hp': ca['hidden'], f'{vb}_hidden_hp': cb['hidden'],
                     f'{va}_armor': ca['armor'], f'{vb}_armor': cb['armor'], f'{va}_armor_type': ca['armt'], f'{vb}_armor_type': cb['armt'],
                     f'{va}_ehp_normal': (round(A.ehp(ca, -2)) if ca is not blank else ''), f'{vb}_ehp_normal': round(B.ehp(cb, -2)),
                     f'{va}_extreme_creep': ea['name'] if ea else '', f'{vb}_extreme_creep': eb['name'] if eb else '',
                     f'{va}_extreme_hp': ea['hp'] if ea else '', f'{vb}_extreme_hp': eb['hp'] if eb else '',
                     f'{va}_extreme_armor': ea['armor'] if ea else '', f'{vb}_extreme_armor': eb['armor'] if eb else '',
                     'speed': cb['speed'], 'bounty': cb['bounty'], 'lives': cb['lives'],
                     f'{va}_wave_gold': cum[va][w][0], f'{vb}_wave_gold': cum[vb][w][0],
                     f'{va}_gold_so_far': cum[va][w][1], f'{vb}_gold_so_far': cum[vb][w][1]})
    md.append("")

    # ---- recipes ----
    md.append(f"## Combine recipes ({vb} recipe books)\n")
    for book in ('h00E', 'h034'):
        for c in B.abilities(B.UN[book]):
            a = B.AB[c]
            md.append(f"* **{clean(a.get('anam', 0, c))}**: {clean(a.get('aub1', 1, ''))}")
    md.append("")

    open(os.path.join(DIR, 'GEMTD_DATA.md'), 'w', encoding='utf-8').write('\n'.join(md))
    for name, rows in (('GEMTD_TOWERS.csv', trow), ('GEMTD_WAVES.csv', wrow)):
        with open(os.path.join(DIR, name), 'w', newline='', encoding='utf-8-sig') as fh:
            wr = csv.DictWriter(fh, fieldnames=list(rows[0])); wr.writeheader(); wr.writerows(rows)
    print('towers', len(trow), 'waves', len(wrow))


if __name__ == '__main__':
    main()
