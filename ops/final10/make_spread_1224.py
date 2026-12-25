# s2 ("spread") variants (Aditya 12/24 21:45: s1 still too bunched, not enough choice at the start of boxed-in; move some
# peds to the other quadrants of the board). Runs in il_aditya after make_scatter_1224.py; reads <name>_s1.json, writes
# <name>_s2.json (+ <name>_m1_s2.json for boxedin/pinned, mirrored as T048). 50 peds kept, robot start/goal unchanged.
#  1. at most 4 peds spawn within 4 m of the robot start (the extras, densest first, are moved out);
#  2. quadrants (split x 15.6, y 12) are balanced to >= 11 peds each: the most crowded peds of full quadrants move;
#  3. a moved ped gets a random free spawn in its new quadrant (>= 1.8 m from other spawns, >= 0.5 m from walls) and its
#     waypoints are shifted by the same vector and kept inside that quadrant, so it keeps wandering there;
#  4. all spawns relaxed to >= 1.8 m apart (<= 1.5 m each), waypoints to >= 1.2 m; start >= 2.5 m, fg3, walls >= 0.35 m.
import sys, os, json, math, random, importlib.machinery
IL = "/root/arena_ws/src/planners/dynamic_gap/il_tools"
ics = importlib.machinery.SourceFileLoader("ics", IL + "/il_crowd_scenarios").load_module()
fm = ics.FreeMap.load(ics.find_map_yaml("/root/arena_ws/src", "gru_learn"))
sys.argv = [sys.argv[0]]
src = open('/root/share/final10/make_scatter_1224.py').read().split("for n in ['amended")[0]
exec(src.replace('fm = ics.FreeMap.load(ics.find_map_yaml("/root/arena_ws/src", "gru_learn"))', ''))  # relax, stats, mirror, d2, r3, D, MX
QX, QY = 15.6, 12.0; XB, YB = (0.5, 30.8), (0.5, 23.4)
quad = lambda p: (p[0] >= QX) * 2 + (p[1] >= QY)
qbox = lambda q: ((QX, XB[1]) if q >= 2 else (XB[0], QX), (QY, YB[1]) if q % 2 else (YB[0], QY))
ok = lambda x, y, c=0.5: fm.clearance(x, y) >= c

def spread(name):
    random.seed(1)
    sc = json.load(open(f"{D}/{name}_s1.json")); P = sc['obstacles']['dynamic']
    S = sc['robots'][0]['start'][:2]; G = sc['robots'][0]['goal'][:2]; before = stats(sc)
    crowd = lambda p: sum(d2(p['pos'], q['pos']) < 3 for q in P if q is not p)
    move = []
    near = sorted([p for p in P if d2(p['pos'], S) < 4], key=lambda p: -crowd(p))
    move += near[4:]
    cnt = [0] * 4
    for p in P:
        if p not in move: cnt[quad(p['pos'])] += 1
    for q in sorted(range(4), key=lambda q: -cnt[q]):
        while cnt[q] > 13:
            c = sorted([p for p in P if p not in move and quad(p['pos']) == q], key=lambda p: -crowd(p))[0]
            move.append(c); cnt[q] -= 1
    for p in move:
        q = min(range(4), key=lambda k: cnt[k]); (x0, x1), (y0, y1) = qbox(q)
        for _ in range(2000):
            n = [random.uniform(x0 + 0.5, x1 - 0.5), random.uniform(y0 + 0.5, y1 - 0.5)]
            if ok(*n) and d2(n, S) > 4 and d2(n, G) > 3.5 and all(d2(n, o['pos']) >= 1.8 for o in P if o is not p): break
        else: continue
        dx, dy = n[0] - p['pos'][0], n[1] - p['pos'][1]; p['pos'] = [r3(n[0]), r3(n[1]), 0.0]; cnt[q] += 1
        for i, w in enumerate(p['waypoints']):
            v = [min(max(w[0] + dx, x0 + 0.3), x1 - 0.3), min(max(w[1] + dy, y0 + 0.3), y1 - 0.3)]
            for _ in range(500):
                if ok(*v) and d2(v, G) > 3.05: break
                v = [random.uniform(x0 + 0.5, x1 - 0.5), random.uniform(y0 + 0.5, y1 - 0.5)]
            p['waypoints'][i] = [r3(v[0]), r3(v[1]), 0.0]
    o = [p['pos'][:2] for p in P]
    sp = relax([list(x) for x in o], o, 1.8, 1.5, [(S, 2.5), (G, 3.05)])
    for p, x in zip(P, sp): p['pos'] = [r3(x[0]), r3(x[1]), 0.0]
    idx = [(i, k) for i, p in enumerate(P) for k in range(len(p['waypoints']))]
    wo = [P[i]['waypoints'][k][:2] for i, k in idx]
    wp = relax([list(x) for x in wo], wo, 1.2, 1.0, [(G, 3.05)])
    for (i, k), x in zip(idx, wp): P[i]['waypoints'][k] = [r3(x[0]), r3(x[1]), 0.0]
    after = stats(sc); qs = [sum(quad(p['pos']) == q for p in P) for q in range(4)]
    after['quadrants_spawn'] = qs; after['within_4m_start'] = sum(d2(p['pos'], S) < 4 for p in P); after['moved'] = len(move)
    sc['_comment'] = (f"{name}_s2 (spread, Aditya 12/24 21:45): from {name}_s1, <= 4 peds within 4 m of the start, quadrants "
                      f"(x 15.6, y 12) balanced to >= 11 peds, moved peds wander in their new quadrant, spawns >= 1.8 m apart. "
                      f"s1 stats {before}. After {after}. " + sc['_comment'])
    json.dump(sc, open(f"{D}/{name}_s2.json", 'w'), indent=2)
    print(f"{name}_s2  s1: {before}\n   s2: {after}")
    return sc

for n in ['amended_1224_10_boxedin_bc4v3bc8', 'amended_1224_9_pinned_v4bc7', 'amended_1224_8_crossstream_v4bc7', 'col_samedir_v11_1']:
    s = spread(n)
    if 'boxedin' in n or 'pinned' in n:
        m = json.loads(json.dumps(s))
        for r in m['robots']:
            for k in ('start', 'goal'):
                v = r[k]; r[k] = [r3(MX - v[0]), v[1]] + ([r3(math.atan2(math.sin(math.pi - v[2]), math.cos(math.pi - v[2])))] if k == 'start' and len(v) > 2 else list(v[2:]))
        for p in m['obstacles']['dynamic']:
            p['pos'] = [r3(MX - p['pos'][0]), p['pos'][1], 0.0]; p['waypoints'] = [[r3(MX - w[0]), w[1], 0.0] for w in p['waypoints']]
        m['_comment'] = f"{n}_m1_s2: {n}_s2 mirrored about x = {MX/2} (as T048 _m1). " + m['_comment']
        json.dump(m, open(f"{D}/{n}_m1_s2.json", 'w'), indent=2); print(f"{n}_m1_s2  {stats(m)}")
