# T046 (jazz): amended 10-stage suite (v6/v11-like collision stages + 3 stages grown from T045 drafts).
# usage (container): python3 make_amended_t046.py <out_dir> [--only N --seed-add K --extra-peds M]   (writes json + preview png to out_dir)
#
# Rules (same conditions as the best_case suites):
# - gru_learn open map, 50 peds per stage, waypoint_mode as the source generator uses (v6/v11/draft peds: 1 with
#   [spawn, end]; filled peds: the il_crowd_scenarios layout's own mode).
# - fg3: goal moved/extended along the robot's route (fan of +-60 deg around the route direction, starting at the source
#   goal) until no ped spawn or waypoint is within 3 m; route length 12-16 m. Points still inside 3 m at the best
#   candidate are pushed radially out to 3.05 m (counted in the stage summary).
# - v6/v11 stages: every ped's spawn and waypoints jittered (seeded, sigma 1.0 m) except the peds that made the recorded
#   contacts (kept as in the source). Situation peds recreate the recorded contacts on the new route: for each chosen
#   T045 contact, k peds cross the robot's straight start->goal line at the same distance from the start and with the same
#   relative heading as the contacting ped, timed (0.30 m/s, jazz ped speed at 50 peds) to arrive between the robot's
#   expected arrival (d / 0.6 m/s + 2 s; the static-map plan is straight, the robot starts from rest) and the source contact
#   time. The same number of non-key peds farthest from the route are removed, so the stage keeps 50.
# - Draft stages: the draft's robot start and the draft peds within 6 m of the start / 2 m of the draft route are kept as in
#   the draft; the rest is filled with il_crowd_scenarios peds (route_scatter + a type layout) along the extended route.
# - Robot >= 1 m from every ped at spawn (spawns pushed out to 1.05 m); spawns >= 0.7 m apart where they were moved.
import sys, os, json, math, random, csv, importlib.machinery, argparse

IL = "/root/arena_ws/src/planners/dynamic_gap/il_tools"
ics = importlib.machinery.SourceFileLoader("ics", IL + "/il_crowd_scenarios").load_module()
SC = "/root/arena_ws/src/arena/simulation-setup/worlds/gru_learn/scenarios/"
HERE = os.path.dirname(os.path.abspath(__file__))
fm = ics.FreeMap.load(ics.find_map_yaml("/root/arena_ws/src", "gru_learn"))
VPED, VROB, NPEDS, GF = 0.30, 0.6, 50, 3.0
CONTACTS = {r["cid"]: r for r in csv.DictReader(open(os.path.join(HERE, "contacts_categorised.csv")))}

ap = argparse.ArgumentParser()
ap.add_argument("out"); ap.add_argument("--only", type=int); ap.add_argument("--seed-add", type=int, default=0)
ap.add_argument("--extra-peds", type=int, default=0, help="harder variant: this many more situation peds per situation")
ap.add_argument("--suffix", default="")
A = ap.parse_args()
os.makedirs(A.out, exist_ok=True)

d2 = lambda a, b: math.hypot(a[0] - b[0], a[1] - b[1])
def wrap(a): return (a + 180.0) % 360.0 - 180.0
def r3(v): return round(float(v), 3)

def seg_dist(p, a, b):
    vx, vy = b[0] - a[0], b[1] - a[1]; L2 = vx * vx + vy * vy
    t = 0 if L2 == 0 else max(0, min(1, ((p[0] - a[0]) * vx + (p[1] - a[1]) * vy) / L2))
    return d2(p, (a[0] + t * vx, a[1] + t * vy))

def pts(p): return [p["pos"][:2]] + [w[:2] for w in p["waypoints"]]

def goal_min(g, peds): return min(d2(g, q) for p in peds for q in pts(p))

def pick_goal(S, G0, peds, Lmin=12.0, Lmax=16.0):
    """Extend/move the goal along the route: candidates on rays from G0 (fan +-60 deg around S->G0), plus points on the
    S->G0 ray itself when G0 is already 12-16 m away. Cost = displacement from G0. First candidate with all ped points
    >= 3 m wins; else the one with the largest min distance."""
    th0 = math.atan2(G0[1] - S[1], G0[0] - S[0]); best = None; cands = []
    for dd in [x * 0.25 for x in range(0, 41)]:
        for dth in sorted(range(-60, 61, 5), key=abs):
            th = th0 + math.radians(dth)
            g = (G0[0] + dd * math.cos(th), G0[1] + dd * math.sin(th))
            L = d2(S, g)
            if not (Lmin <= L <= Lmax) or fm.clearance(*g) < 1.5 or not fm.line_clear(S, g, 0.6):
                continue
            cands.append((dd + 0.01 * abs(dth), g))
    cands.sort()
    for c, g in cands:
        m = goal_min(g, peds)
        if m >= GF:
            return g, m
        if best is None or m > best[1]:
            best = (g, m)
    return best

def push_clear(peds, g, S):
    """Push spawns/waypoints within 3 m of the goal out to 3.05 m, spawns within 1 m of the robot out to 1.05 m."""
    n = 0
    def out(q, c, r):
        a = math.atan2(q[1] - c[1], q[0] - c[0]) if d2(q, c) > 1e-3 else random.uniform(0, 6.28)
        for k in range(0, 360, 10):  # rotate if the pushed point is not free
            aa = a + math.radians(k if k <= 180 else 180 - k)
            p = (c[0] + r * math.cos(aa), c[1] + r * math.sin(aa))
            if fm.clearance(*p) >= 0.6: return p
        return (c[0] + r * math.cos(a), c[1] + r * math.sin(a))
    for p in peds:
        if d2(p["pos"], g) < GF:
            q = out(p["pos"], g, GF + 0.05); p["pos"] = [r3(q[0]), r3(q[1]), 0.0]; n += 1
        if d2(p["pos"], S) < 1.0:
            q = out(p["pos"], S, 1.05); p["pos"] = [r3(q[0]), r3(q[1]), 0.0]; n += 1
        for w in p["waypoints"]:
            if d2(w, g) < GF:
                q = out(w, g, GF + 0.05); w[0], w[1] = r3(q[0]), r3(q[1]); n += 1
    return n

def mkped(name, pos, wps, mode=1):
    return ics.ped(name, pos, wps, mode)

def jitter(peds, keys, rng, sigma=1.0):
    placed = [p["pos"][:2] for p in peds if p["name"] in keys]
    for p in peds:
        if p["name"] in keys:
            continue
        same0 = d2(p["pos"], p["waypoints"][0]) < 1e-6
        for _ in range(200):
            q = (p["pos"][0] + rng.gauss(0, sigma), p["pos"][1] + rng.gauss(0, sigma))
            if fm.clearance(*q) >= 0.6 and all(d2(q, o) >= 0.7 for o in placed):
                break
        p["pos"] = [r3(q[0]), r3(q[1]), 0.0]; placed.append(q)
        for i, w in enumerate(p["waypoints"]):
            if i == 0 and same0:
                w[0], w[1] = p["pos"][0], p["pos"][1]; continue
            for _ in range(200):
                q = (w[0] + rng.gauss(0, sigma), w[1] + rng.gauss(0, sigma))
                if fm.clearance(*q) >= 0.6: break
            w[0], w[1] = r3(q[0]), r3(q[1])

def situation(S, G, cid, n, rng, spread_s=None):
    """n peds crossing the S->G line at the contact's distance from start, with its relative heading."""
    r = CONTACTS[cid]
    d = min(float(r["dist_from_start"]), 0.85 * d2(S, G)); d = max(d, 1.6)
    rel = float(r["rel_heading_deg"]) if r["rel_heading_deg"] else wrap(float(r["ped_heading_deg"]) - float(r["robot_heading_deg"]))
    th_r = math.atan2(G[1] - S[1], G[0] - S[0]); th_p = th_r + math.radians(rel)
    P = (S[0] + d * math.cos(th_r), S[1] + d * math.sin(th_r))
    ux, uy = math.cos(th_p), math.sin(th_p)
    t_fast, t_src = d / VROB + 2.0, float(r["t"])
    lo, hi = min(t_fast, t_src), max(t_fast, t_src)
    out, notes = [], []
    for k in range(n):
        tk = lo + (hi - lo) * (k / (n - 1) if n > 1 else 0.5) + rng.uniform(-0.5, 0.5)
        lat = rng.uniform(-0.5, 0.5)
        Pk = (P[0] - uy * lat, P[1] + ux * lat)
        back = VPED * tk
        while back > 0.5:
            pos = (Pk[0] - ux * back, Pk[1] - uy * back)
            if fm.clearance(*pos) >= 0.6 and d2(pos, S) >= 1.05: break
            back -= 0.25
        pos = (Pk[0] - ux * back, Pk[1] - uy * back)
        fwd = 7.0
        while fwd > 2 and fm.clearance(Pk[0] + ux * fwd, Pk[1] + uy * fwd) < 0.6: fwd -= 0.25
        end = (Pk[0] + ux * fwd, Pk[1] + uy * fwd)
        out.append((pos, [pos, end]))
        notes.append("%.1fs%s" % (tk, "" if abs(back - VPED * tk) < 0.01 else "(spawn capped: arrives at %.1fs)" % (back / VPED)))
    desc = "%s %s: d %.1f m, rel heading %+.0f, %d ped(s) arriving %s" % (cid, r["type"], d, rel, n, ", ".join(notes))
    return out, desc

def v_stage(num, typ, src, keys, sits, seed, comment):
    rng = random.Random(1000 + seed + A.seed_add)
    sc = json.load(open(SC + src)); S = tuple(sc["robots"][0]["start"][:2]); G0 = tuple(sc["robots"][0]["goal"][:2])
    peds = sc["obstacles"]["dynamic"]
    assert len(peds) == 50 and all(p["waypoint_mode"] == 1 for p in peds)
    jitter(peds, keys, rng)
    # preliminary goal (for the route direction of the situation peds); final goal re-picked after adding them
    G, _ = pick_goal(S, G0, peds)
    new, descs = [], []
    for cid, n in sits:
        o, d = situation(S, G, cid, n + A.extra_peds, rng); new += o; descs.append(d)
    # drop the non-key peds farthest from the route
    cand = sorted([p for p in peds if p["name"] not in keys], key=lambda p: -seg_dist(p["pos"], S, G))
    drop = set(p["name"] for p in cand[:len(new)])
    peds = [p for p in peds if p["name"] not in drop]
    for i, (pos, w) in enumerate(new):
        peds.append(mkped("sit%d" % i, pos, w, 1))
    G, gm = pick_goal(S, G0, peds)
    pushed = push_clear(peds, G, S)
    for i, p in enumerate(peds):  # pedsim needs unique names; keep key names visible in the comment
        p["name"] = "agent%d" % i if not p["name"].startswith("agent") else p["name"]
    names = set();
    for i, p in enumerate(peds):
        if p["name"] in names or p["name"].startswith("sit"): p["name"] = "agent%d" % (100 + i)
        names.add(p["name"])
    return finish(num, typ, src, S, G, peds, seed, comment + " Kept unjittered: %s. Situation peds: %s." % (", ".join(sorted(keys)), "; ".join(descs)),
                  pushed, sc["robots"][0])

def d_stage(num, typ, draft, fill_layout, seed, comment, srcname):
    rng = random.Random(2000 + seed + A.seed_add)
    sc = json.load(open(SC + draft + ".json")); S = tuple(sc["robots"][0]["start"][:2]); G0 = tuple(sc["robots"][0]["goal"][:2])
    D = sc["obstacles"]["dynamic"]
    core = [p for p in D if d2(p["pos"], S) <= 6.0 or seg_dist(p["pos"], S, G0) <= 2.0]
    G, _ = pick_goal(S, G0, core)
    nfill = NPEDS - len(core)
    if nfill < 0:  # keep the closest 50
        core = sorted(core, key=lambda p: d2(p["pos"], S))[:NPEDS]; nfill = 0
    fr = ics.Frame(S, G)
    fill = []
    if nfill:
        k1 = nfill // 3 + A.extra_peds  # type layout
        k1 = min(k1, nfill)
        lay = ics.make_peds(fm, fr, S, G, k1, fill_layout, random.Random(rng.random()), 3.0, 0.6, 2.5, goal_free=GF)
        rest = ics.make_peds(fm, fr, S, G, nfill - len(lay), "route_scatter", random.Random(rng.random()), 3.0, 0.6, 2.5,
                             corridor=4.0, goal_free=GF)
        allp = [q["pos"][:2] for q in core]; nlay = 0
        for j, (pos, w, m) in enumerate(lay + rest):
            if all(d2(pos, q) >= 0.7 for q in allp):
                fill.append(mkped("f", pos, w, m)); allp.append(pos); nlay += j < len(lay)
        for _ in range(50):  # top up with route_scatter peds until the stage has 50
            if len(core) + len(fill) >= NPEDS: break
            for pos, w, m in ics.make_peds(fm, fr, S, G, NPEDS - len(core) - len(fill), "route_scatter", random.Random(rng.random()),
                                           3.0, 0.6, 2.5, corridor=4.0, goal_free=GF):
                if len(core) + len(fill) < NPEDS and all(d2(pos, q) >= 0.7 for q in allp):
                    fill.append(mkped("f", pos, w, m)); allp.append(pos)
    peds = core + fill
    for i, p in enumerate(peds):
        p["name"] = "agent%d" % i
    G, gm = pick_goal(S, G0, peds)
    pushed = push_clear(peds, G, S)
    return finish(num, typ, srcname, S, G, peds, seed,
                  comment + " Kept from the draft: %d peds (within 6 m of the start or 2 m of the draft route); filled: %d (%s %d + route_scatter %d)."
                  % (len(core), len(fill), fill_layout, nlay, len(fill) - nlay) + " Draft: %s.json." % draft, pushed, sc["robots"][0])

rows = []
def finish(num, typ, src, S, G, peds, seed, comment, pushed, robot0):
    name = "amended_1224_%d_%s_%s%s" % (num, typ, src.replace("0_50ped_middle_start_", "").replace(".json", ""), A.suffix)
    yaw = robot0["start"][2] if len(robot0["start"]) > 2 else 0.0
    sc = {"_comment": "T046 %s: %s Source %s, seed %d. Goal fg3: no ped spawn/waypoint within 3 m (pushed %d points). Route %.1f m."
                      % (name, comment, src, seed, pushed, d2(S, G)),
          "robots": [{"start": [r3(S[0]), r3(S[1]), r3(yaw)], "goal": [r3(G[0]), r3(G[1]), 0.0]}],
          "obstacles": {"static": [], "dynamic": peds}}
    gm = goal_min(G, peds); sm = min(d2(p["pos"], S) for p in peds)
    on_route = sum(1 for p in peds if seg_dist(p["pos"], S, G) <= 3.0)
    path = os.path.join(A.out, name + ".json")
    json.dump(sc, open(path, "w"), indent=1)
    ics.draw_preview(fm, sc, os.path.join(A.out, name + ".png"), "%s: %d peds, %.1f m" % (name, len(peds), d2(S, G)))
    rows.append(dict(name=name, src=src, peds=len(peds), route_m=round(d2(S, G), 1), goal_min_m=round(gm, 2),
                     start_min_m=round(sm, 2), peds_within3m_of_route=on_route, pushed=pushed, comment=sc["_comment"]))
    print(name, len(peds), round(d2(S, G), 1), "goal_min %.2f start_min %.2f on_route %d pushed %d" % (gm, sm, on_route, pushed), flush=True)

V6, V11 = "0_50ped_middle_start_v6.json", "0_50ped_middle_start_v11.json"
STAGES = [
 (1, lambda: v_stage(1, "startcrowd", V6, {"agent43", "agent1", "agent42", "agent25"},
    [("jazz_ff0_v6_ep01_c1", 2), ("jazz_ff0_rec_v6_ep09_c1", 2), ("jazz_ff0_v6_ep02_c1", 1)], 1,
    "v6-like, contacts near the start (T5 robot braking in the start crowd, T4 ped from the left at 2.6 m).")),
 (2, lambda: v_stage(2, "midcross", V6, {"agent16", "agent0"},
    [("jazz_ff0_rec_v6_ep09_c2", 4), ("jazz_ff0_rec_v6_ep02_c1", 2)], 2,
    "v6-like, middle crossing (T1 crowd stream from the left at 9 m, T2 single ped from the right at 8 m).")),
 (3, lambda: v_stage(3, "latecross", V6, {"agent34", "agent5"},
    [("jazz_ff0_rec_v6_ep00_c1", 2), ("jazz_ff0_rec_v6_ep05_c1", 1), ("jazz_ff0_v6_ep03_c1", 1)], 3,
    "v6-like, late single crossings near the old goal (T4/T2 peds from the left at 13 m, T2 from the right).")),
 (4, lambda: v_stage(4, "turncross", V6, {"agent0", "agent5", "agent6"},
    [("jazz_ff0_v6_ep00_c1", 2), ("jazz_ff0_v6_ep04_c1", 1), ("jazz_ff0_rec_v6_ep01_c1", 1)], 4,
    "v6-like, contacts where the source robot turned south at 7-8 m (T4/T2 from the right) plus a late T2 from the left.")),
 (5, lambda: v_stage(5, "nwstream", V11, {"agent26", "agent17", "agent11", "agent42", "agent15"},
    [("jazz_ff0_rec_v11_ep08_c1", 4), ("jazz_ff0_rec_v11_ep03_c1", 2)], 5,
    "v11-like, the north-west crossing stream (T1: westbound peds cross from the left at 7.6-8.2 m, agent26 family).")),
 (6, lambda: v_stage(6, "cornerstop", V11, {"agent26", "agent42"},
    [("jazz_ff0_rec_v11_ep04_c1", 3), ("silverbolt_ff0_nodyn_v11_ep00_c1", 2)], 6,
    "v11-like, robot braking at the corner and the stream walking into it (T5 at 5.8 m, T1 at 7.1 m).")),
 (7, lambda: v_stage(7, "swcross", V11, {"agent17", "agent42", "agent26"},
    [("jazz_ff0_rec_v11_ep02_c1", 3), ("silverbolt_ff0_nodyn_v11_ep02_c1", 2)], 7,
    "v11-like, ped stream crossing from the right/front at 6.3 m (T1 agent17) plus the early start-crowd contact at 1.5 m.")),
 (8, lambda: d_stage(8, "crossstream", "col_crowdcross_v11_2", "cross", 8,
    "Crossing-stream type (T1, as in v4 ep00 and best_case stage 7 ep03), grown from T045 draft col_crowdcross_v11_2 (reproduced T1 1/3, min 0.49 m); fill: cross layout.", "v4bc7")),
 (9, lambda: d_stage(9, "pinned", "col_stopped_v11_1", "cluster", 9,
    "Pinned-in-a-cluster type (T5 robot stopped in a crowd, as in v4 ep03 and best_case stage 7 ep01), grown from T045 draft col_stopped_v11_1 (reproduced 2/3, min 0.48 m); fill: milling clusters on the route.", "v4bc7")),
 (10, lambda: d_stage(10, "boxedin", "col_singlecross_bc5_1", "edgemill", 10,
    "Dithering/boxed-in type (robot slowed to 0.14-0.27 m/s among route_scatter peds, as in best_case stage 4 ep03 and the bc5 reproduction; v3/stage 8 head-on peds come from the route_scatter fill), grown from T045 draft col_singlecross_bc5_1 (reproduced 1/3, min 0.51 m); fill: edge-milling groups.", "bc4v3bc8")),
]
for num, f in STAGES:
    if A.only is None or A.only == num:
        f()
json.dump(rows, open(os.path.join(A.out, "_summary%s.json" % A.suffix), "w"), indent=1)
