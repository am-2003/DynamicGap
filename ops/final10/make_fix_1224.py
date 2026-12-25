# Fixes after Aditya's s3 MGS drive (12/24 22:18). Runs in il_aditya after make_scatter_1224.py + make_mid_1224.py.
#  nwstream_f1: in the drive a pair of fill peds (agent34 + agent28) walked through the robot start at t 1.4 s. Every
#    non-key fill ped spawning within 5 m that is < 2.5 m from the start or whose first leg passes < 1.2 m from it, is moved (spawn
#    rotated around the start, then pushed out) until spawn >= 2.5 m and first leg >= 1.2 m from the start. The NW-stream
#    key peds (agent11, 15, 17, 26, 42) are untouched.
#  pinned_m1_s4: the same ped (agent12) pinned the robot at t 5.6-8.2 s in two episodes. Very slightly more scatter:
#    spawns relaxed 1.7 -> 1.8 m apart (<= 0.6 m each), start clearance 2.5 -> 2.9 m; waypoints 1.2 -> 1.3 m (<= 0.4 m).
#  midcross_v6_s3: replaces same direction (too easy); amended_1224_2_midcross_v6 through the same s1 + s3 steps.
import json, math
src = open('/root/share/final10/make_mid_1224.py').read().split("\nfor n in ['amended")[0]
exec(src)   # relax, stats, scatter (via make_scatter), mid, d2, r3, D, fm, ok
def seg(p, a, b):
    ax, ay = b[0] - a[0], b[1] - a[1]; L = ax * ax + ay * ay
    t = 0 if L == 0 else max(0, min(1, ((p[0] - a[0]) * ax + (p[1] - a[1]) * ay) / L))
    return math.hypot(p[0] - a[0] - t * ax, p[1] - a[1] - t * ay)

# nwstream
n = 'amended_1224_5_nwstream_v11'; sc = json.load(open(f"{D}/{n}.json")); P = sc['obstacles']['dynamic']
S = sc['robots'][0]['start'][:2]; KEY = {'agent11', 'agent15', 'agent17', 'agent26', 'agent42'}; moved = []
tgt = lambda p: p['waypoints'][1][:2] if d2(p['waypoints'][0], p['pos']) <= 0.5 and len(p['waypoints']) > 1 else p['waypoints'][0][:2]
bad = lambda p, x, t: d2(x, S) < 2.5 or seg(S, x, t) < 1.2
for p in P:
    t = tgt(p)
    if p['name'] in KEY or d2(p['pos'], S) > 5 or not bad(p, p['pos'], t): continue
    if d2(p['waypoints'][0], p['pos']) <= 0.5: p['waypoints'][0] = list(p['pos'])
    a0 = math.atan2(p['pos'][1] - S[1], p['pos'][0] - S[0]); r0 = max(2.6, d2(p['pos'], S)); done = False
    for r in (r0, r0 + 0.5, r0 + 1.0, r0 + 1.5, r0 + 2.0, r0 + 2.5, r0 + 3.0):
        for da in (0, 0.25, -0.25, 0.5, -0.5, 0.8, -0.8, 1.1, -1.1, 1.5, -1.5, 2.0, -2.0, 2.6, -2.6, 3.1):
            x = [S[0] + r * math.cos(a0 + da), S[1] + r * math.sin(a0 + da)]
            if ok(*x, 0.4) and not bad(p, x, t) and all(d2(x, q['pos']) >= 0.9 for q in P if q is not p):
                if p['waypoints'][0][:2] == p['pos'][:2]: p['waypoints'][0] = [r3(x[0]), r3(x[1]), 0.0]
                moved.append(f"{p['name']} {p['pos'][:2]}->{[r3(x[0]), r3(x[1])]}"); p['pos'] = [r3(x[0]), r3(x[1]), 0.0]; done = True; break
        if done: break
    if not done: moved.append(p['name'] + ' NOT MOVED')
sc['_comment'] = f"{n}_f1 (start cleared, Aditya 12/24 22:18): moved {moved}. " + sc['_comment']
json.dump(sc, open(f"{D}/{n}_f1.json", 'w'), indent=2); print(f"{n}_f1  moved {len(moved)}: {moved}\n   {stats(sc)}")

# pinned_m1
n = 'amended_1224_9_pinned_v4bc7_m1'; sc = json.load(open(f"{D}/{n}_s3.json")); P = sc['obstacles']['dynamic']
S = sc['robots'][0]['start'][:2]; G = sc['robots'][0]['goal'][:2]; b = stats(sc)
o = [p['pos'][:2] for p in P]; sp = relax([list(x) for x in o], o, 1.8, 0.6, [(S, 2.9), (G, 3.05)])
for p, x in zip(P, sp): p['pos'] = [r3(x[0]), r3(x[1]), 0.0]
idx = [(i, k) for i, p in enumerate(P) for k in range(len(p['waypoints']))]; wo = [P[i]['waypoints'][k][:2] for i, k in idx]
wp = relax([list(x) for x in wo], wo, 1.3, 0.4, [(G, 3.05)])
for (i, k), x in zip(idx, wp): P[i]['waypoints'][k] = [r3(x[0]), r3(x[1]), 0.0]
a12 = [p for p in P if p['name'] == 'agent12'][0]
sc['_comment'] = f"{n}_s4 (very slightly more scatter than s3; agent12 pinned the robot twice): s3 {b}. " + sc['_comment']
json.dump(sc, open(f"{D}/{n}_s4.json", 'w'), indent=2)
print(f"{n}_s4  s3: {b}\n   s4: {stats(sc)}  agent12 start dist {d2(a12['pos'], S):.2f}")

# midcross replacement
n = 'amended_1224_2_midcross_v6'; scatter(n); mid(n)
