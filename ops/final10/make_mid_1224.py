# s3 (between s1 and s2; Aditya 12/24 21:54: s2 too easy). From <name>_s1.json:
#  - peds within 4 m of the robot start capped halfway between s1's count and s2's cap of 4 (densest extras move);
#  - exactly 2 peds per quadrant (split x 15.6, y 12) are moved (densest first, incl. the start extras) to a free spot near
#    the quadrant centre pulled 25% towards the board centre, and wander within ~3 m of it;
#  - all spawns relaxed to >= 1.7 m apart (s1 1.6, s2 1.8; <= 2 m each), waypoints >= 1.2 m; start >= 2.5 m, fg3, walls.
# Writes <name>_s3.json (+ <name>_m1_s3.json for boxedin/pinned, mirrored as T048).
import sys, os, json, math, random, importlib.machinery
IL = "/root/arena_ws/src/planners/dynamic_gap/il_tools"
ics = importlib.machinery.SourceFileLoader("ics", IL + "/il_crowd_scenarios").load_module()
fm = ics.FreeMap.load(ics.find_map_yaml("/root/arena_ws/src", "gru_learn"))
src = open('/root/share/final10/make_scatter_1224.py').read().split("for n in ['amended")[0]
exec(src.replace('fm = ics.FreeMap.load(ics.find_map_yaml("/root/arena_ws/src", "gru_learn"))', ''))
BX, BY = 15.6, 12.0; QC = [(8.05, 6.25), (8.05, 17.7), (23.2, 6.25), (23.2, 17.7)]
quad = lambda p: (p[0] >= BX) * 2 + (p[1] >= BY)
ok = lambda x, y, c=0.5: fm.clearance(x, y) >= c

def mid(name):
    random.seed(2)
    sc = json.load(open(f"{D}/{name}_s1.json")); P = sc['obstacles']['dynamic']
    S = sc['robots'][0]['start'][:2]; G = sc['robots'][0]['goal'][:2]; before = stats(sc)
    crowd = lambda p: sum(d2(p['pos'], q['pos']) < 3 for q in P if q is not p)
    n1 = sum(d2(p['pos'], S) < 4 for p in P); cap = math.ceil((n1 + 4) / 2)
    move = sorted([p for p in P if d2(p['pos'], S) < 4], key=lambda p: -crowd(p))[cap:]
    while len(move) < 8:
        move.append(sorted([p for p in P if p not in move], key=lambda p: -crowd(p))[0])
    move = move[:max(8, len(move))]
    slots = [q for q in range(4) for _ in range(2)]
    extra = len(move) - 8  # start extras beyond 8 go back near the start ring edge (4-5 m out) instead
    for k, p in enumerate(move):
        if k < 8:
            q = slots[k]; c = QC[q]; a = (c[0] + 0.25 * (BX - c[0]), c[1] + 0.25 * (BY - c[1]))
            for _ in range(3000):
                n = [a[0] + random.uniform(-2.5, 2.5), a[1] + random.uniform(-2.5, 2.5)]
                if ok(*n) and d2(n, S) > 4 and d2(n, G) > 3.5 and all(d2(n, o['pos']) >= 1.7 for o in P if o is not p): break
            else: continue
            p['pos'] = [r3(n[0]), r3(n[1]), 0.0]
            for i in range(len(p['waypoints'])):
                for _ in range(500):
                    v = [n[0] + random.uniform(-3, 3), n[1] + random.uniform(-3, 3)]
                    if ok(*v) and d2(v, G) > 3.05: break
                p['waypoints'][i] = [r3(v[0]), r3(v[1]), 0.0]
        else:
            d = d2(p['pos'], S); ux, uy = ((p['pos'][0] - S[0]) / d, (p['pos'][1] - S[1]) / d) if d > 1e-6 else (1, 0)
            for r in (4.3, 4.8, 5.3, 6.0):
                n = [S[0] + ux * r, S[1] + uy * r]
                if ok(*n): p['pos'] = [r3(n[0]), r3(n[1]), 0.0]; break
    o = [p['pos'][:2] for p in P]
    sp = relax([list(x) for x in o], o, 1.7, 2.0, [(S, 2.5), (G, 3.05)])
    for p, x in zip(P, sp): p['pos'] = [r3(x[0]), r3(x[1]), 0.0]
    idx = [(i, k) for i, p in enumerate(P) for k in range(len(p['waypoints']))]
    wo = [P[i]['waypoints'][k][:2] for i, k in idx]
    wp = relax([list(x) for x in wo], wo, 1.2, 1.0, [(G, 3.05)])
    for (i, k), x in zip(idx, wp): P[i]['waypoints'][k] = [r3(x[0]), r3(x[1]), 0.0]
    for p in P:  # fg3 again (waypoint relaxation can nudge points back inside 3 m of the goal)
        for q in [p['pos']] + p['waypoints']:
            d = d2(q, G)
            if d < 3.0:
                ux, uy = ((q[0] - G[0]) / d, (q[1] - G[1]) / d) if d > 1e-6 else (1.0, 0.0)
                a0 = math.atan2(uy, ux); done = False
                for da in (0, 0.3, -0.3, 0.6, -0.6, 0.9, -0.9, 1.2, -1.2, 1.6, -1.6, 2.0, -2.0, 2.5, -2.5, 3.1):
                    for r in (3.05, 3.4):
                        n = [G[0] + math.cos(a0 + da) * r, G[1] + math.sin(a0 + da) * r]
                        if fm.clearance(n[0], n[1]) >= 0.35: q[0], q[1] = r3(n[0]), r3(n[1]); done = True; break
                    if done: break
    after = stats(sc); after['quadrants_spawn'] = [sum(quad(p['pos']) == q for p in P) for q in range(4)]
    after['within_4m_start'] = sum(d2(p['pos'], S) < 4 for p in P); after['s1_within_4m'] = n1; after['moved_to_quadrants'] = min(8, len(move))
    sc['_comment'] = (f"{name}_s3 (between s1 and s2, Aditya 12/24 21:54): from {name}_s1, <= {cap} peds within 4 m of the start, "
                      f"2 peds per quadrant moved near its centre (25% towards the board centre), spawns >= 1.7 m apart. "
                      f"s1 stats {before}. After {after}. " + sc['_comment'])
    json.dump(sc, open(f"{D}/{name}_s3.json", 'w'), indent=2)
    print(f"{name}_s3  s1: {before}\n   s3: {after}")
    return sc

for n in ['amended_1224_10_boxedin_bc4v3bc8', 'amended_1224_9_pinned_v4bc7', 'amended_1224_8_crossstream_v4bc7', 'col_samedir_v11_1']:
    s = mid(n)
    if 'boxedin' in n or 'pinned' in n:
        m = json.loads(json.dumps(s))
        for r in m['robots']:
            for k in ('start', 'goal'):
                v = r[k]; r[k] = [r3(MX - v[0]), v[1]] + ([r3(math.atan2(math.sin(math.pi - v[2]), math.cos(math.pi - v[2])))] if k == 'start' and len(v) > 2 else list(v[2:]))
        for p in m['obstacles']['dynamic']:
            p['pos'] = [r3(MX - p['pos'][0]), p['pos'][1], 0.0]; p['waypoints'] = [[r3(MX - w[0]), w[1], 0.0] for w in p['waypoints']]
        m['_comment'] = f"{n}_m1_s3: {n}_s3 mirrored about x = {MX/2} (as T048 _m1). " + m['_comment']
        json.dump(m, open(f"{D}/{n}_m1_s3.json", 'w'), indent=2); print(f"{n}_m1_s3  {stats(m)}")
