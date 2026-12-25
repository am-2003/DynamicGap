# How close peds get to the robot's goal in every scenario of a suite yaml (runs anywhere, read-only).
# points = spawns + waypoints; path = the straight legs peds walk (spawn -> wp0 -> ... -> last, and last -> wp0 since pedsim
# loops the waypoints). A leg can cut through the goal area even when every point is far from it.
import json, math, re, sys
def seg(p, a, b):
    ax, ay = b[0] - a[0], b[1] - a[1]; L = ax * ax + ay * ay
    t = 0 if L == 0 else max(0, min(1, ((p[0] - a[0]) * ax + (p[1] - a[1]) * ay) / L))
    return math.hypot(p[0] - a[0] - t * ax, p[1] - a[1] - t * ay)
R = float(sys.argv[2]) if len(sys.argv) > 2 else 3.0
for f in dict.fromkeys(re.findall(r'file: (\S+)', open(sys.argv[1]).read())):
    d = json.load(open(f)); G = d['robots'][0]['goal'][:2]; P = d['obstacles']['dynamic']
    pt = min(math.dist(q[:2], G) for p in P for q in [p['pos']] + p['waypoints'])
    bad = []
    for p in P:
        W = [p['pos'][:2]] + [w[:2] for w in p['waypoints']]; legs = list(zip(W, W[1:])) + ([(W[-1], W[1])] if len(W) > 2 else [])
        m = min(seg(G, a, b) for a, b in legs)
        if m < R: bad.append((p['name'], round(m, 1)))
    pm = min([m for _, m in bad] or [99])
    print(f"{f[:54]:56} closest point {pt:4.1f} m | peds whose path passes < {R:.0f} m: {len(bad):2d}" + (f" (closest {pm} m)" if bad else ""))
