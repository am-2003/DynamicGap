# Rework of boxed-in, boxed-in mirrored and midcross (Aditya 12/25 23:34): with no peds near the goal (_ps) they dropped to
# 1/25 contacts each, so they need pressure in the MIDDLE of the route instead. From <name>_ps.json:
#  - the 8 peds whose walking paths stay farthest from the robot's route are turned into crossers: each paces back and
#    forth across the start->goal line (spawn 2.5-6 m on one side, turning point 2.5-6 m on the other side), placed
#    from 15% of the route up to where the crossing line is still 5.5 m from the goal, staggered along it and alternating sides, so the robot meets a crossing flow mid-route;
#  - crossers start >= 1.3 m from every other spawn and >= 3 m from the robot start, their whole path stays >= 5.5 m from
#    the goal (so the no-peds-near-the-goal rule still holds) and >= 0.35 m from walls.
# Everything else (other 42 peds, robot start/goal) unchanged. Runs in il_aditya. usage: make_rework_1225.py <name>_ps.json ...
# -> <name>_rw.json
import json, math, random, sys, importlib.machinery
IL = "/root/arena_ws/src/planners/dynamic_gap/il_tools"
ics = importlib.machinery.SourceFileLoader("ics", IL + "/il_crowd_scenarios").load_module()
fm = ics.FreeMap.load(ics.find_map_yaml("/root/arena_ws/src", "gru_learn"))
NC, RG = 8, 5.5; r3 = lambda v: round(float(v), 3)
def segd(p, a, b):
    ax, ay = b[0] - a[0], b[1] - a[1]; L = ax * ax + ay * ay
    t = 0 if L == 0 else max(0, min(1, ((p[0] - a[0]) * ax + (p[1] - a[1]) * ay) / L))
    return math.hypot(p[0] - a[0] - t * ax, p[1] - a[1] - t * ay)
def legs(W): return list(zip(W, W[1:])) + ([(W[-1], W[1])] if len(W) > 2 else [])
def free_leg(a, b):
    n = max(1, int(math.dist(a, b) / 0.3))
    return all(fm.clearance(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) >= 0.35 for i in range(n + 1))
for f in sys.argv[1:]:
    random.seed(7); sc = json.load(open(f)); P = sc['obstacles']['dynamic']
    S = sc['robots'][0]['start'][:2]; G = sc['robots'][0]['goal'][:2]; L = math.dist(S, G)
    ux, uy = (G[0] - S[0]) / L, (G[1] - S[1]) / L; nx, ny = -uy, ux
    W = {p['name']: [p['pos'][:2]] + [w[:2] for w in p['waypoints']] for p in P}
    route_d = {n: min(segd(q, S, G) for q in w) for n, w in W.items()}
    pick = sorted(P, key=lambda p: -route_d[p['name']])[:NC]
    umax = max(0.3, (L - RG - 0.8) / L)  # the crossing line must stay >= RG from the goal
    us = [0.15 + (umax - 0.15) * k / (NC - 1) for k in range(NC)]; random.shuffle(us)
    made, failed = [], []
    for k, p in enumerate(pick):
        side = 1 if k % 2 == 0 else -1; ok = False
        for _ in range(3000):
            u = (us[k] + random.uniform(-0.05, 0.05)) * L; v1, v2 = random.uniform(2.5, 6), random.uniform(2.5, 6)
            a = (S[0] + u * ux + side * v1 * nx, S[1] + u * uy + side * v1 * ny)
            b = (S[0] + u * ux - side * v2 * nx, S[1] + u * uy - side * v2 * ny)
            if fm.clearance(*a) < 0.5 or fm.clearance(*b) < 0.5: continue
            if math.dist(a, S) < 3 or segd(G, a, b) < RG: continue
            if any(math.dist(a, q['pos'][:2]) < 1.3 for q in P if q is not p): continue
            if not free_leg(a, b): continue
            ok = True; break
        if not ok: failed.append(p['name']); continue
        p['pos'] = [r3(a[0]), r3(a[1]), 0.0]; p['waypoints'] = [[r3(b[0]), r3(b[1]), 0.0], [r3(a[0]), r3(a[1]), 0.0]]
        made.append(f"{p['name']}@{u / L:.2f}")
    near = min(segd(G, x, y) for p in P for x, y in legs([p['pos'][:2]] + [w[:2] for w in p['waypoints']]))
    mid = sum(0.15 * L <= (p['pos'][0] - S[0]) * ux + (p['pos'][1] - S[1]) * uy <= 0.8 * L and abs((p['pos'][0] - S[0]) * nx + (p['pos'][1] - S[1]) * ny) <= 4 for p in P)
    info = dict(crossers=len(made), failed=failed, peds_mid_route=mid, closest_path_to_goal_m=round(near, 2), start_min=round(min(math.dist(S, p['pos'][:2]) for p in P), 2))
    sc['_comment'] = f"_rw (mid-route crossers, Aditya 12/25 23:34): {made}; {info}. " + sc.get('_comment', '')
    o = f.replace('_ps.json', '_rw.json'); json.dump(sc, open(o, 'w'), indent=2); print(f"{o[:52]:54} {info}")
