# s1 ("scattered") variants of the 4 crowded final10 stages + mirrors (Aditya 12/24: too crowded, no gaps, robot spawned
# into crowds). Runs in il_aditya (FreeMap wall check). Reads /root/share/final10/<name>.json, writes <name>_s1.json and,
# for boxedin/pinned, <name>_m1_s1.json (mirror x' = 31.25 - x of the s1 file, as T048). Ped count unchanged (50).
# Spawns: relaxed apart to >= 1.6 m from each other and >= 2.5 m from the robot start (each moved <= 2.5 m, kept >= 0.35 m
#   from walls). Waypoints: relaxed apart to >= 1.2 m from every other ped's waypoints (moved <= 1.5 m), so peds don't
#   converge on the same spots. fg3 (nothing within 3 m of the goal) kept. Robot start/goal unchanged.
import sys, os, json, math, importlib.machinery, random
IL = "/root/arena_ws/src/planners/dynamic_gap/il_tools"
ics = importlib.machinery.SourceFileLoader("ics", IL + "/il_crowd_scenarios").load_module()
fm = ics.FreeMap.load(ics.find_map_yaml("/root/arena_ws/src", "gru_learn"))
D = "/root/share/final10"; MX = 31.25
d2 = lambda a, b: math.hypot(a[0] - b[0], a[1] - b[1]); r3 = lambda v: round(float(v), 3)

def relax(pts, orig, dmin, maxshift, avoid, iters=300):
    random.seed(0)
    for _ in range(iters):
        moved = 0
        for i, p in enumerate(pts):
            fx = fy = 0.0
            for j, q in enumerate(pts):
                if i == j: continue
                d = d2(p, q)
                if d < dmin:
                    if d < 1e-6: ux, uy = random.uniform(-1, 1), random.uniform(-1, 1)
                    else: ux, uy = (p[0] - q[0]) / d, (p[1] - q[1]) / d
                    fx += ux * (dmin - d) * 0.5; fy += uy * (dmin - d) * 0.5
            for c, r in avoid:
                d = d2(p, c)
                if d < r:
                    ux, uy = ((p[0] - c[0]) / d, (p[1] - c[1]) / d) if d > 1e-6 else (1.0, 0.0)
                    fx += ux * (r - d + 0.05); fy += uy * (r - d + 0.05)
            if abs(fx) + abs(fy) < 1e-4: continue
            n = [p[0] + fx, p[1] + fy]
            o = orig[i]; s = d2(n, o)
            if s > maxshift: n = [o[0] + (n[0] - o[0]) * maxshift / s, o[1] + (n[1] - o[1]) * maxshift / s]
            for k in range(10):
                if fm.clearance(n[0], n[1]) >= 0.35: break
                n = [(n[0] + p[0]) / 2, (n[1] + p[1]) / 2]
            else: continue
            pts[i] = n; moved += 1
        if not moved: break
    return pts

def stats(sc):
    P = sc['obstacles']['dynamic']; S = sc['robots'][0]['start']; G = sc['robots'][0]['goal']
    sp = [p['pos'] for p in P]
    nn = [min(d2(a, b) for b in sp if b is not a) for a in sp]
    return dict(peds=len(P), near_start_3m=sum(d2(S, a) < 3 for a in sp), start_min=round(min(d2(S, a) for a in sp), 2),
                spawn_nn_min=round(min(nn), 2), spawn_nn_mean=round(sum(nn) / len(nn), 2),
                goal_min=round(min(d2(G, q) for p in P for q in [p['pos']] + p['waypoints']), 2),
                wall_min=round(min(fm.clearance(q[0], q[1]) for p in P for q in [p['pos']] + p['waypoints']), 2))

def scatter(name):
    sc = json.load(open(f"{D}/{name}.json")); P = sc['obstacles']['dynamic']
    S = sc['robots'][0]['start'][:2]; G = sc['robots'][0]['goal'][:2]; before = stats(sc)
    o = [p['pos'][:2] for p in P]
    sp = relax([list(x) for x in o], o, 1.6, 2.5, [(S, 2.5), (G, 3.05)])
    for p, x in zip(P, sp): p['pos'] = [r3(x[0]), r3(x[1]), 0.0]
    idx = [(i, k) for i, p in enumerate(P) for k in range(len(p['waypoints']))]
    wo = [P[i]['waypoints'][k][:2] for i, k in idx]
    wp = relax([list(x) for x in wo], wo, 1.2, 1.5, [(G, 3.05)])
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
    after = stats(sc)
    sc['_comment'] = (f"{name}_s1 (scattered, Aditya 12/24: too crowded, no gaps, robot dropped into crowds): spawns relaxed "
                      f"to >= 1.6 m apart and >= 2.5 m from the robot start (each moved <= 2.5 m), waypoints to >= 1.2 m "
                      f"apart (<= 1.5 m), wall clearance >= 0.35 m, fg3 kept; 50 peds, robot unchanged. Before {before}. "
                      f"After {after}. Source comment: " + sc.get('_comment', ''))
    json.dump(sc, open(f"{D}/{name}_s1.json", 'w'), indent=2)
    print(f"{name}_s1\n  before {before}\n  after  {after}")
    return sc

def mirror(sc, name):
    sc = json.loads(json.dumps(sc))
    for r in sc['robots']:
        for k in ('start', 'goal'):
            v = r[k]; r[k] = [r3(MX - v[0]), v[1]] + ([r3(math.atan2(math.sin(math.pi - v[2]), math.cos(math.pi - v[2])))] if k == 'start' and len(v) > 2 else list(v[2:]))
    for p in sc['obstacles']['dynamic']:
        p['pos'] = [r3(MX - p['pos'][0]), p['pos'][1], 0.0]
        p['waypoints'] = [[r3(MX - w[0]), w[1], 0.0] for w in p['waypoints']]
    sc['_comment'] = f"{name}_m1_s1: {name}_s1 mirrored about x = {MX/2} (as T048 _m1). " + sc['_comment']
    json.dump(sc, open(f"{D}/{name}_m1_s1.json", 'w'), indent=2)
    print(f"{name}_m1_s1\n  after  {stats(sc)}")

for n in ['amended_1224_10_boxedin_bc4v3bc8', 'amended_1224_9_pinned_v4bc7', 'amended_1224_8_crossstream_v4bc7', 'col_samedir_v11_1']:
    s = scatter(n)
    if 'boxedin' in n or 'pinned' in n: mirror(s, n)
