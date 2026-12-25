# Goal clearance for every final stage (Aditya 12/25 13:33: peds >= 2-3 m from the goal in all envs, so DG's go-to-goal
# mode near the goal doesn't add noise; shift the peds and their starting positions away from the goal).
#  1. every spawn and waypoint within 4 m of the goal is pushed straight out to 4.0-4.4 m (nearest free direction);
#  2. a walking leg (spawn -> wp0 -> ... -> last, and last -> wp0, since pedsim loops) that still passes < 3 m from the goal
#     is bent round the goal: waypoints on a 4-6 m circle every <= 50 deg, shorter way round if it is free, else the other way.
# Robot start/goal and everything else unchanged. Runs in il_aditya. usage: make_goalclear_all_1225.py <file.json> ...
# -> <name>_gc.json next to each, and prints spawns/legs near the goal before and after.
import json, math, sys, importlib.machinery
IL = "/root/arena_ws/src/planners/dynamic_gap/il_tools"
ics = importlib.machinery.SourceFileLoader("ics", IL + "/il_crowd_scenarios").load_module()
fm = ics.FreeMap.load(ics.find_map_yaml("/root/arena_ws/src", "gru_learn"))
RP, R, RC = 4.0, 3.0, 4.0; r3 = lambda v: round(float(v), 3); ok = lambda x: fm.clearance(x[0], x[1]) >= 0.35
def segd(p, a, b):
    ax, ay = b[0] - a[0], b[1] - a[1]; L = ax * ax + ay * ay
    t = 0 if L == 0 else max(0, min(1, ((p[0] - a[0]) * ax + (p[1] - a[1]) * ay) / L))
    return math.hypot(p[0] - a[0] - t * ax, p[1] - a[1] - t * ay)
def onring(G, ang, rs):
    for da in (0, 0.15, -0.15, 0.3, -0.3, 0.5, -0.5, 0.8, -0.8, 1.2, -1.2):
        for r in rs:
            x = [G[0] + r * math.cos(ang + da), G[1] + r * math.sin(ang + da)]
            if ok(x): return x
    return None
def push(G, q):
    if math.dist(q, G) >= RP: return q
    ang = math.atan2(q[1] - G[1], q[0] - G[0]) if math.dist(q, G) > 1e-3 else 0.0
    return onring(G, ang, (RP, RP + 0.2, RP + 0.4, RP + 1.0)) or q
def arc(G, a, b):
    """waypoints round the goal from a's side to b's side, both ways tried; the first way whose points are all free and whose
    legs all clear R wins (shorter way first)."""
    ta, tb = math.atan2(a[1] - G[1], a[0] - G[0]), math.atan2(b[1] - G[1], b[0] - G[0])
    d0 = (tb - ta + math.pi) % (2 * math.pi) - math.pi
    if abs(d0) < 1e-6: d0 = math.pi / 2
    best = None
    for d in (d0, d0 - math.copysign(2 * math.pi, d0)):
        for rc in (RC, RC + 0.5, RC + 1.0, RC + 2.0):
            n = max(1, math.ceil(abs(d) / math.radians(50)))
            pts = [[G[0] + rc * math.cos(ta + d * k / n), G[1] + rc * math.sin(ta + d * k / n)] for k in range(n + 1)]
            if not all(ok(x) for x in pts): continue
            chain = [a] + pts + [b]; m = min(segd(G, u, v) for u, v in zip(chain, chain[1:]))
            if m >= R: return pts
            if best is None or m > best[0]: best = (m, pts)
    return best[1] if best else []
def stats(G, P):
    sp = sum(math.dist(p['pos'][:2], G) < R for p in P); bad = 0; worst = 99.0
    for p in P:
        W = [p['pos'][:2]] + [w[:2] for w in p['waypoints']]; legs = list(zip(W, W[1:])) + ([(W[-1], W[1])] if len(W) > 2 else [])
        m = min(segd(G, a, b) for a, b in legs); worst = min(worst, m); bad += m < R
    return dict(spawns_lt3m=sp, peds_path_lt3m=bad, closest_path_m=round(worst, 2))
for f in sys.argv[1:]:
    d = json.load(open(f)); G = d['robots'][0]['goal'][:2]; P = d['obstacles']['dynamic']; before = stats(G, P)
    for p in P:
        s = push(G, p['pos'][:2]); p['pos'] = [r3(s[0]), r3(s[1]), 0.0]
        W = [s] + [push(G, w[:2]) for w in p['waypoints']]
        out = [W[0]]
        for b in W[1:]:
            a = out[-1]
            if segd(G, a, b) < R: out += arc(G, a, b)
            out.append(b)
        if len(out) > 2 and segd(G, out[-1], out[1]) < R:   # wrap: pedsim loops from the last waypoint to the first one
            out += arc(G, out[-1], out[1])
        p['waypoints'] = [[r3(x[0]), r3(x[1]), 0.0] for x in out[1:]]
    after = stats(G, P)
    d['_comment'] = (f"_gc (goal clearance, Aditya 12/25): spawns/waypoints within {RP} m of the goal pushed out, legs passing < {R} m bent "
                     f"round a {RC} m circle; before {before}, after {after}. " + d.get('_comment', ''))
    o = f[:-5] + '_gc.json'; json.dump(d, open(o, 'w'), indent=2); print(f"{o[:62]:64} before {before}  after {after}")
