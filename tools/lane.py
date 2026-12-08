"""Reconstruct a lane's creep route (spawn -> checkpoints -> mine) from the map script."""
import re, math, mpq

def load(path):
    j = mpq.MPQ(path).read('war3map.j').decode('latin1')
    return re.sub(r'[\r\n]+', '\n', j)

def route(j, spawn_var='dr', first='zx'):
    rects = {k: tuple(float(x) for x in v) for k, *v in
             re.findall(r'set (\w+)=Rect\((-?[\d.]+),(-?[\d.]+),(-?[\d.]+),(-?[\d.]+)\)', j)}
    enter = dict(re.findall(r'TriggerRegisterEnterRectSimple\((\w+),(\w+)\)', j))     # trigger -> rect
    action = dict(re.findall(r'TriggerAddAction\((\w+),function (\w+)\)', j))         # trigger -> function
    bodies = dict(re.findall(r'function (\w+) takes nothing\s*\nreturns nothing\n(.*?)\nendfunction', j, re.S))
    globals_ = dict(re.findall(r'set (\w+\[\d+\])=(\w+)\n', j))                       # e.g. Z[1]=zx
    nxt = {}
    for trig, rect in enter.items():
        body = bodies.get(action.get(trig, ''), '')
        mm = re.search(r'IssuePointOrder\w*\([^,]+,[^,]+,GetRectCenter\(([\w\[\]]+)\)\)', body)
        if mm:
            tgt = globals_.get(mm.group(1), mm.group(1))
            nxt.setdefault(rect, tgt)
    centre = lambda r: ((rects[r][0] + rects[r][2]) / 2, (rects[r][1] + rects[r][3]) / 2)
    chain = [spawn_var, first]
    while chain[-1] in nxt and nxt[chain[-1]] not in chain and len(chain) < 30:
        chain.append(nxt[chain[-1]])
    pts = [centre(r) for r in chain if r in rects]
    length = sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))
    return chain, pts, length, rects

if __name__ == '__main__':
    import sys
    j = load(sys.argv[1])
    chain, pts, length, rects = route(j)
    print('route:', ' -> '.join(chain))
    for r, p in zip(chain, pts):
        print(f'  {r:4} {p}')
    print('straight-line length: %.0f' % length)
