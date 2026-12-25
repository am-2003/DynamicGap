# T048 (jazz): hardened (_h1) and mirrored (_m1) variants for hard_1224. Runs in il_aditya (needs il_crowd_scenarios
# FreeMap for the wall-clearance check); reads the T047 scenario copies, writes new files only.
# usage: python3 make_hard_t048.py <t047_scenarios_dir> <contact_pos.csv> <out_dir>
#
# _h1 (stages with pooled contact-episode rate 30-40%): the same situation, made denser where its contacts happened.
#   For every ped that made a recorded contact in the stage (jazz bags, contact_pos.csv), 3 clones walk the same path,
#   spawned 0.9 m ahead and 0.9 / 1.8 m behind it along its walking direction (spawn -> its position at the contact),
#   waypoints shifted by the same vector. At ~0.3 m/s (jazz ped speed per sim s at 50 peds) that puts a ped on the
#   contact line ~3 s before, and ~3 s and ~6 s after the original contacting ped, so the robot meets the stream even when
#   its own timing differs between episodes. The same number of non-key peds farthest from the straight start->goal
#   line are removed, so the stage keeps its ped count. Robot start/goal unchanged.
# _m1 (stages with pooled rate >= 60%): the whole scenario mirrored about the vertical centre line of gru_learn's free
#   space (x' = 31.25 - x; free cells x 0.35..30.9 m), robot yaw -> pi - yaw. Peds keep every other field (vmax, group, mode).
# Both: fg3 (no ped spawn/waypoint within 3 m of the goal; points inside are pushed radially to 3.05 m) and robot >= 1 m from
# every ped spawn (pushed to 1.05 m); clone spawns >= 0.7 m from other spawns (shifted up to 1 m sideways / 0.6 m along,
# waypoints alike); every point is checked for >= 0.25 m wall clearance.
import sys, os, json, math, csv, importlib.machinery

IL = "/root/arena_ws/src/planners/dynamic_gap/il_tools"
ics = importlib.machinery.SourceFileLoader("ics", IL + "/il_crowd_scenarios").load_module()
fm = ics.FreeMap.load(ics.find_map_yaml("/root/arena_ws/src", "gru_learn"))
SRC, CPOS, OUT = sys.argv[1:4]
os.makedirs(OUT, exist_ok=True)
MIRROR_X = 31.25
d2 = lambda a, b: math.hypot(a[0] - b[0], a[1] - b[1])
r3 = lambda v: round(float(v), 3)

H1 = ['amended_1224_1_startcrowd_v6', 'amended_1224_2_midcross_v6', 'col_stopped_v11_1', 'col_singlecross_v6_2']
# col_headon_v6_1 (100%) is not mirrored: its head-on ped (agent5) spawns 1.5 m from the goal, so fg3 would remove the
# situation; the kept original stays in the suite as it is.
M1 = ['dean_clusters_6x4_tight_sp0.65_v7_nogroups', 'amended_1224_10_boxedin_bc4v3bc8', 'amended_1224_9_pinned_v4bc7']
OFFS = [0.9, -0.9, -1.8]

def seg_dist(p, a, b):
    ax, ay = b[0] - a[0], b[1] - a[1]; L = ax * ax + ay * ay
    t = 0 if L == 0 else max(0, min(1, ((p[0] - a[0]) * ax + (p[1] - a[1]) * ay) / L))
    return math.hypot(p[0] - a[0] - t * ax, p[1] - a[1] - t * ay)

def push(pt, c, r):
    d = d2(pt, c)
    if d >= r: return pt, False
    if d < 1e-6: ux, uy = 1.0, 0.0
    else: ux, uy = (pt[0] - c[0]) / d, (pt[1] - c[1]) / d
    return [c[0] + ux * (r + 0.05), c[1] + uy * (r + 0.05)] + list(pt[2:]), True

def finish(sc):
    S, G = sc['robots'][0]['start'], sc['robots'][0]['goal']; n = 0
    for p in sc['obstacles']['dynamic']:
        p['pos'], a = push(p['pos'], G, 3.0); n += a
        p['pos'], a = push(p['pos'], S, 1.0); n += a
        for i, w in enumerate(p['waypoints']):
            p['waypoints'][i], a = push(w, G, 3.0); n += a
        p['pos'] = [r3(p['pos'][0]), r3(p['pos'][1]), 0.0]
        p['waypoints'] = [[r3(w[0]), r3(w[1]), 0.0] for w in p['waypoints']]
    P = sc['obstacles']['dynamic']
    chk = dict(
        pushed=n,
        goal_min=min(d2(G, q) for p in P for q in [p['pos']] + p['waypoints']),
        start_min=min(d2(S, p['pos']) for p in P),
        wall_min=min(fm.clearance(q[0], q[1]) for p in P for q in [p['pos']] + p['waypoints'] + [S, G]),
        spawn_sep_min=min(d2(a['pos'], b['pos']) for i, a in enumerate(P) for b in P[i + 1:]),
        peds=len(P), route=d2(S, G))
    return chk

def harden(name, contacts):
    sc = json.load(open(os.path.join(SRC, name + '.json')))
    P = sc['obstacles']['dynamic']; by = {p['name']: p for p in P}
    S, G = sc['robots'][0]['start'], sc['robots'][0]['goal']
    keys = []
    for c in contacts:
        if c['ped_id'] not in keys: keys.append(c['ped_id'])
    clones = []; nxt = max(int(p['name'][5:]) for p in P) + 1
    for k in keys:
        p = by[k]; cs = [c for c in contacts if c['ped_id'] == k]
        cpos = [float(cs[0]['ped_x']), float(cs[0]['ped_y'])]
        dx, dy = cpos[0] - p['pos'][0], cpos[1] - p['pos'][1]; L = math.hypot(dx, dy)
        if L < 0.5:  # contact right at spawn: use the direction to the first waypoint that is not the spawn
            w = next(w for w in p['waypoints'] if d2(w, p['pos']) > 0.5); dx, dy = w[0] - p['pos'][0], w[1] - p['pos'][1]
            L = math.hypot(dx, dy)
        ux, uy = dx / L, dy / L
        for s in OFFS:
            v = (ux * s, uy * s)
            q = dict(p); q['name'] = 'agent%d' % nxt; nxt += 1
            q['pos'] = [p['pos'][0] + v[0], p['pos'][1] + v[1], 0.0]
            q['waypoints'] = [[w[0] + v[0], w[1] + v[1], 0.0] for w in p['waypoints']]
            q['_clone_of'] = k
            # spawn >= 0.7 m from every other spawn: shift the clone (and its waypoints) sideways if needed
            others = [o['pos'] for o in P if o['name'] != k] + [c['pos'] for c in clones] + [p['pos']]
            best = None
            for al in (0.0, 0.3, -0.3, 0.6, -0.6):
                for lat in (0.0, 0.35, -0.35, 0.7, -0.7, 1.0, -1.0):
                    cand = [q['pos'][0] - uy * lat + ux * al, q['pos'][1] + ux * lat + uy * al]
                    sep = min(d2(cand, o) for o in others)
                    ok = sep >= 0.7 and d2(cand, S) >= 1.05 and fm.clearance(cand[0], cand[1]) >= 0.3
                    if best is None or (ok, sep) > (best[0], best[1]): best = (ok, sep, lat, al, cand)
                    if ok: break
                if best[0]: break
            _, _, lat, al, cand = best
            q['pos'] = cand + [0.0]
            q['waypoints'] = [[w[0] - uy * lat + ux * al, w[1] + ux * lat + uy * al, 0.0] for w in q['waypoints']]
            clones.append(q)
    # pull any clone point that left free space back along -v until it has 0.3 m clearance
    for q in clones:
        for pt in [q['pos']] + q['waypoints']:
            for _ in range(40):
                if fm.clearance(pt[0], pt[1]) >= 0.3: break
                cx, cy = 15.6, 12.0; d = d2(pt, (cx, cy)); pt[0] += (cx - pt[0]) / d * 0.1; pt[1] += (cy - pt[1]) / d * 0.1
    # drop the same number of non-key peds farthest from the straight route
    cand = sorted([p for p in P if p['name'] not in keys], key=lambda p: -seg_dist(p['pos'], S, G))
    drop = {p['name'] for p in cand[:len(clones)]}
    newP = [p for p in P if p['name'] not in drop]
    for q in clones: q.pop('_clone_of'); newP.append(q)
    sc['obstacles']['dynamic'] = newP
    chk = finish(sc)
    cn = {q['name'] for q in clones}
    chk['clone_sep_min'] = min(d2(a['pos'], b['pos']) for a in newP if a['name'] in cn for b in newP if b is not a)
    chk['clone_start_min'] = min(d2(a['pos'], S) for a in newP if a['name'] in cn)
    srcc = sc.get('_comment', '')
    sc = {'_comment': ('T048 %s_h1 (hardened once): %s with 3 clones (0.9 m ahead, 0.9 and 1.8 m behind along its walking '
                       'direction, waypoints shifted alike) of each ped that made a recorded jazz contact (%s), so the '
                       'stream that hit the robot is denser at the same place and timing spread +-3..6 s; %d non-key peds '
                       'farthest from the start->goal line removed to keep %d peds. fg3 + robot>=1 m kept (%d points pushed). '
                       'Source comment: %s') % (name, name, ', '.join(keys), len(drop), chk['peds'], chk['pushed'], srcc),
          **{k: v for k, v in sc.items() if k != '_comment'}}
    return sc, chk, dict(keys=keys, clones=len(clones), dropped=sorted(drop))

def mirror(name):
    sc = json.load(open(os.path.join(SRC, name + '.json')))
    for r in sc['robots']:
        for k in ('start', 'goal'):
            v = r[k]; r[k] = [r3(MIRROR_X - v[0]), v[1]] + ([r3(math.atan2(math.sin(math.pi - v[2]), math.cos(math.pi - v[2])))] if k == 'start' and len(v) > 2 else list(v[2:]))
    for p in sc['obstacles']['dynamic']:
        p['pos'] = [MIRROR_X - p['pos'][0], p['pos'][1], 0.0]
        p['waypoints'] = [[MIRROR_X - w[0], w[1], 0.0] for w in p['waypoints']]
    for s in sc['obstacles'].get('static', []) or []:
        raise SystemExit('static obstacles not handled: ' + name)
    chk = finish(sc)
    srcc = sc.get('_comment', '')
    sc = {'_comment': ('T048 %s_m1: %s mirrored about x = %.3f (vertical centre line of gru_learn free space), robot yaw '
                       'pi - yaw; everything else unchanged (%d points pushed for fg3/robot 1 m). Source comment: %s')
                      % (name, name, MIRROR_X / 2, chk['pushed'], srcc),
          **{k: v for k, v in sc.items() if k != '_comment'}}
    return sc, chk, {}

C = list(csv.DictReader(open(CPOS)))
summary = {}
for n in H1:
    cs = [c for c in C if c['stage'] == n]
    sc, chk, info = harden(n, cs)
    json.dump(sc, open(os.path.join(OUT, n + '_h1.json'), 'w'), indent=2)
    summary[n + '_h1'] = dict(chk, **info)
for n in M1:
    sc, chk, info = mirror(n)
    json.dump(sc, open(os.path.join(OUT, n + '_m1.json'), 'w'), indent=2)
    summary[n + '_m1'] = chk
json.dump(summary, open(os.path.join(OUT, 'build_summary_t048.json'), 'w'), indent=1)
for k, v in summary.items():
    print(k, {a: (round(b, 2) if isinstance(b, float) else b) for a, b in v.items() if a != 'dropped'})
