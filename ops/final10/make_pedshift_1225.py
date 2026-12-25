# No pedestrians near the goal (Aditya 12/25 14:58, after watching the _gc run: peds still near the goal). The _gc fix bent paths
# round a 4 m circle, which put a ring of traffic round the goal. This one instead SHIFTS each ped whose walking path comes
# within R = 5 m of the goal: its spawn and all its waypoints move together (same shape, same route) straight away from the
# goal, by the smallest distance that clears R (then +0.5 m), staying >= 0.35 m from walls and >= 2.5 m from the robot start.
# If straight away doesn't fit, directions up to +-90 deg are tried. Robot start and goal, and every ped already clear,
# are unchanged. Dean: the fast wall peds are left exactly as before (lined up; they may pass the goal) and each slow
# cluster moves as one block so it keeps its shape (Aditya 12/25 15:10). Paths = spawn -> wp0 -> ... -> last, plus last -> wp0 (pedsim loops). Runs in il_aditya.
# usage: make_pedshift_1225.py <file.json> ...  -> <name>_ps.json next to each; prints before/after.
import json, math, sys, importlib.machinery
IL = "/root/arena_ws/src/planners/dynamic_gap/il_tools"
ics = importlib.machinery.SourceFileLoader("ics", IL + "/il_crowd_scenarios").load_module()
fm = ics.FreeMap.load(ics.find_map_yaml("/root/arena_ws/src", "gru_learn"))
R = 5.0; r3 = lambda v: round(float(v), 3)
def segd(p, a, b):
    ax, ay = b[0] - a[0], b[1] - a[1]; L = ax * ax + ay * ay
    t = 0 if L == 0 else max(0, min(1, ((p[0] - a[0]) * ax + (p[1] - a[1]) * ay) / L))
    return math.hypot(p[0] - a[0] - t * ax, p[1] - a[1] - t * ay)
def pts(p): return [p['pos'][:2]] + [w[:2] for w in p['waypoints']]
def pathd(G, W):
    legs = list(zip(W, W[1:])) + ([(W[-1], W[1])] if len(W) > 2 else [])
    return min(segd(G, a, b) for a, b in legs) if legs else math.dist(G, W[0])
def legs_free(W):
    legs = list(zip(W, W[1:])) + ([(W[-1], W[1])] if len(W) > 2 else [])
    for a, b in legs:
        n = max(1, int(math.dist(a, b) / 0.3))
        if any(fm.clearance(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) < 0.35 for i in range(n + 1)): return False
    return True
def stats(G, S, P):
    d = [pathd(G, pts(p)) for p in P if not p.get('group', '').startswith('wall')]
    return dict(peds_path_lt5m=sum(x < R for x in d), closest_path_m=round(min(d), 2), start_min=round(min(math.dist(S, p['pos'][:2]) for p in P), 2))
for f in sys.argv[1:]:
    sc = json.load(open(f)); G = sc['robots'][0]['goal'][:2]; S = sc['robots'][0]['start'][:2]; P = sc['obstacles']['dynamic']
    before = stats(G, S, P); moved = []; failed = []
    # Dean stages: the fast wall peds (group wall*) stay exactly as they were (Aditya: keep the wall lined up, it may pass the
    # goal); a cluster (group cluster*) is shifted as one block so it keeps its formation; other peds one by one.
    units = {}
    for p in P:
        g = p.get('group', '')
        if g.startswith('wall'): continue
        units.setdefault(g if g.startswith('cluster') else p['name'], []).append(p)
    for key, U in units.items():
        Ws = [pts(p) for p in U]
        if min(pathd(G, W) for W in Ws) >= R: continue
        allp = [q for W in Ws for q in W]
        cx, cy = sum(x for x, _ in allp) / len(allp), sum(y for _, y in allp) / len(allp)
        a0 = math.atan2(cy - G[1], cx - G[0]) if math.dist((cx, cy), G) > 0.1 else math.atan2(G[1] - S[1], G[0] - S[0])
        done = None
        for da in (0, 0.26, -0.26, 0.52, -0.52, 0.79, -0.79, 1.05, -1.05, 1.31, -1.31, 1.57, -1.57):
            ux, uy = math.cos(a0 + da), math.sin(a0 + da)
            for k in range(1, 61):
                t = 0.25 * k; Vs = [[(x + ux * t, y + uy * t) for x, y in W] for W in Ws]
                if all(pathd(G, V) >= R + 0.5 and math.dist(V[0], S) >= 2.5 and legs_free(V) for V in Vs): done = (Vs, t); break
            if done: break
        if not done: failed.append(key); continue
        Vs, t = done
        for p, V in zip(U, Vs): p['pos'] = [r3(V[0][0]), r3(V[0][1]), 0.0]; p['waypoints'] = [[r3(x), r3(y), 0.0] for x, y in V[1:]]
        moved.append(f"{key}:{t:.1f}m")
    after = stats(G, S, P); after['moved'] = len(moved); after['failed'] = failed
    sc['_comment'] = (f"_ps (no peds near the goal, Aditya 12/25): every ped whose path came within {R} m of the goal shifted away from it "
                      f"as a whole (same route shape), {moved}; before {before}, after {after}. " + sc.get('_comment', ''))
    o = f[:-5] + '_ps.json'; json.dump(sc, open(o, 'w'), indent=2); print(f"{o[:58]:60} before {before} after {after}")
