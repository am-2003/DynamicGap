# goal-path clearance (Aditya 12/25 13:32: peds must stay >= 2-3 m from the goal so DG's go-to-goal mode near the goal
# doesn't add noise). Points were already >= 3 m from the goal, but walking legs between them could cut through it.
# For every ped, every leg (spawn -> wp0 -> ... -> last, and last -> wp0 since pedsim loops) that passes < R = 3 m from the
# goal gets a detour waypoint on the 3.3 m circle round the goal (on the side the leg passes, nearest free spot), repeated
# until every leg clears R. Nothing else changes. Runs in il_aditya. usage: make_goalpath_1225.py <file.json> ... ->
# <name>_gp.json next to each.
import json, math, sys, importlib.machinery
IL = "/root/arena_ws/src/planners/dynamic_gap/il_tools"
ics = importlib.machinery.SourceFileLoader("ics", IL + "/il_crowd_scenarios").load_module()
fm = ics.FreeMap.load(ics.find_map_yaml("/root/arena_ws/src", "gru_learn"))
R, RD = 3.0, 3.3; r3 = lambda v: round(float(v), 3)
def close(p, a, b):
    ax, ay = b[0] - a[0], b[1] - a[1]; L = ax * ax + ay * ay
    t = 0 if L == 0 else max(0, min(1, ((p[0] - a[0]) * ax + (p[1] - a[1]) * ay) / L))
    c = (a[0] + t * ax, a[1] + t * ay); return math.hypot(p[0] - c[0], p[1] - c[1]), c
def detour(G, a, b):
    d, c = close(G, a, b)
    ang = math.atan2(c[1] - G[1], c[0] - G[0]) if d > 1e-3 else math.atan2(b[1] - a[1], b[0] - a[0]) + math.pi / 2
    for da in (0, 0.25, -0.25, 0.5, -0.5, 0.8, -0.8, 1.1, -1.1, 1.5, -1.5, 2.0, -2.0, 2.6, -2.6, 3.1):
        for r in (RD, RD + 0.4, RD + 0.8):
            x = [G[0] + r * math.cos(ang + da), G[1] + r * math.sin(ang + da)]
            if fm.clearance(x[0], x[1]) >= 0.35: return x
    return None
def fix_path(G, W):
    """W = [spawn, wp0, ..., last]; returns new waypoint list (without spawn), count of detours, failures"""
    n_det, fails = 0, 0
    out = [W[0]]
    for b in W[1:]:
        a = out[-1]; guard = 0
        while close(G, a, b)[0] < R and guard < 4:
            x = detour(G, a, b)
            if x is None: fails += 1; break
            out.append(x); a = x; n_det += 1; guard += 1
        out.append(b)
    # wrap leg last -> first waypoint
    if len(out) > 2:
        a, b = out[-1], out[1]; guard = 0; extra = []
        while close(G, a, b)[0] < R and guard < 4:
            x = detour(G, a, b)
            if x is None: fails += 1; break
            extra.append(x); a = x; n_det += 1; guard += 1
        out += extra
    return out[1:], n_det, fails
for f in sys.argv[1:]:
    d = json.load(open(f)); G = d['robots'][0]['goal'][:2]; P = d['obstacles']['dynamic']; tot = fails = peds = 0
    for p in P:
        W = [p['pos'][:2]] + [w[:2] for w in p['waypoints']]
        nw, k, fl = fix_path(G, W); tot += k; fails += fl; peds += k > 0
        if k: p['waypoints'] = [[r3(x[0]), r3(x[1]), 0.0] for x in nw]
    worst = 99.0
    for p in P:
        W = [p['pos'][:2]] + [w[:2] for w in p['waypoints']]; legs = list(zip(W, W[1:])) + ([(W[-1], W[1])] if len(W) > 2 else [])
        worst = min(worst, min(close(G, a, b)[0] for a, b in legs))
    info = dict(peds_rerouted=peds, detour_waypoints=tot, failures=fails, closest_path_to_goal_m=round(worst, 2))
    d['_comment'] = f"_gp (goal path >= {R} m, Aditya 12/25): detour waypoints on the {RD} m circle round the goal, {info}. " + d.get('_comment', '')
    o = f[:-5] + '_gp.json'; json.dump(d, open(o, 'w'), indent=2); print(f"{o[:60]:62} {info}")
