# pinned_m1_s5 (Abdel 12/25): DynamicGap switches to a straight go-to-goal mode once the goal is visible inside a gap, so
# peds near the goal cause contacts that aren't about gap choice. From <name>_m1_s4.json:
#  - every ped spawning within 5 m of the goal is moved to a free spot in the middle of the route (15-80% of the way from
#    start to goal, within 5 m of the start-goal line, else anywhere 5.3-10 m from the goal; >= 1.5 m from other spawns, >= 2.9 m from the start), so the crowd
#    the robot has to pick a gap through is mid-route instead of at the goal (Abdel: "may be too easy");
#  - every waypoint within 5 m of the goal is pushed out to 5.1-6 m (nearest free direction).
# Runs in il_aditya after final10_s4_build.sh. Writes <name>_s5.json; args <name> <source suffix> (default pinned_m1 from s4;
# 12/25 13:31 also pinned from s3, Aditya: goal still close to peds in pinned).
import json, math, random, importlib.machinery
IL = "/root/arena_ws/src/planners/dynamic_gap/il_tools"
ics = importlib.machinery.SourceFileLoader("ics", IL + "/il_crowd_scenarios").load_module()
fm = ics.FreeMap.load(ics.find_map_yaml("/root/arena_ws/src", "gru_learn"))
D = "/root/share/final10"; RG = 5.0; random.seed(3)
d2 = lambda a, b: math.hypot(a[0] - b[0], a[1] - b[1]); r3 = lambda v: round(float(v), 3)
ok = lambda x, y, c=0.5: fm.clearance(x, y) >= c
import sys
n, SRC = (sys.argv[1], sys.argv[2]) if len(sys.argv) > 2 else ('amended_1224_9_pinned_v4bc7_m1', 's4')  # e.g. amended_1224_9_pinned_v4bc7 s3
sc = json.load(open(f"{D}/{n}_{SRC}.json")); P = sc['obstacles']['dynamic']
S = sc['robots'][0]['start'][:2]; G = sc['robots'][0]['goal'][:2]
ux, uy = (G[0] - S[0]) / d2(S, G), (G[1] - S[1]) / d2(S, G); nx, ny = -uy, ux; Lr = d2(S, G)
near = lambda q: d2(q, G) < RG
b_sp = sum(near(p['pos']) for p in P); b_wp = sum(near(w) for p in P for w in p['waypoints'])
moved, failed = [], []
for p in P:
    if not near(p['pos']): continue
    x = None
    for k in range(20000):  # mid-route band first; after 8000 tries, anywhere 5.3-10 m from the goal
        if k < 8000:
            u, v = random.uniform(0.15, 0.8) * Lr, random.uniform(-5, 5)
            c = [S[0] + u * ux + v * nx, S[1] + u * uy + v * ny]
        else:
            a, r = random.uniform(-math.pi, math.pi), random.uniform(RG + 0.3, 10)
            c = [G[0] + r * math.cos(a), G[1] + r * math.sin(a)]
        if ok(*c) and d2(c, G) > RG + 0.3 and d2(c, S) > 2.9 and all(d2(c, q['pos']) >= 1.5 for q in P if q is not p): x = c; break
    if x is None: failed.append(p['name']); continue
    dx, dy = x[0] - p['pos'][0], x[1] - p['pos'][1]; p['pos'] = [r3(x[0]), r3(x[1]), 0.0]; moved.append(p['name'])
    p['waypoints'] = [[r3(w[0] + dx), r3(w[1] + dy), 0.0] if ok(w[0] + dx, w[1] + dy, 0.35) else w for w in p['waypoints']]
for p in P:
    for w in p['waypoints']:
        if not near(w): continue
        a0 = math.atan2(w[1] - G[1], w[0] - G[0]); done = False
        for da in (0, 0.3, -0.3, 0.6, -0.6, 0.9, -0.9, 1.3, -1.3, 1.8, -1.8, 2.4, -2.4, 3.1):
            for r in (RG + 0.1, RG + 0.5, RG + 1.0):
                x = [G[0] + r * math.cos(a0 + da), G[1] + r * math.sin(a0 + da)]
                if ok(*x, 0.35): w[0], w[1] = r3(x[0]), r3(x[1]); done = True; break
            if done: break
        if not done: failed.append(p['name'] + ' wp')
a_sp = sum(near(p['pos']) for p in P); a_wp = sum(near(w) for p in P for w in p['waypoints'])
mid = sum(0.15 * Lr <= (p['pos'][0] - S[0]) * ux + (p['pos'][1] - S[1]) * uy <= 0.8 * Lr and abs((p["pos"][0] - S[0]) * nx + (p["pos"][1] - S[1]) * ny) <= 5 for p in P)
wall = min(fm.clearance(q[0], q[1]) for p in P for q in [p['pos']] + p['waypoints'])
info = dict(goal_radius=RG, spawns_near_goal=f"{b_sp}->{a_sp}", waypoints_near_goal=f"{b_wp}->{a_wp}", moved_mid_route=len(moved),
            peds_mid_route_band=mid, start_min=round(min(d2(p['pos'], S) for p in P), 2), wall_min=round(wall, 2), failed=failed)
sc['_comment'] = (f"{n}_s5 (Abdel 12/25: no peds near the goal, DG's go-to-goal mode; and too easy): from {n}_{SRC}, spawns within "
                  f"{RG} m of the goal moved to the middle of the route, waypoints pushed out of the {RG} m goal disk. {info}. " + sc['_comment'])
json.dump(sc, open(f"{D}/{n}_s5.json", 'w'), indent=2); print(f"{n}_s5", info)
