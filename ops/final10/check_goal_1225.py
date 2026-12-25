# peds near the goal in every scenario of a suite yaml (spawns / waypoints within 5 m, closest point). Runs anywhere.
import json, math, re, sys
for f in re.findall(r'file: (\S+)', open(sys.argv[1]).read()):
    d = json.load(open(f)); G = d['robots'][0]['goal'][:2]; P = d['obstacles']['dynamic']
    sp = sum(math.dist(p['pos'][:2], G) < 5 for p in P); wp = sum(math.dist(w[:2], G) < 5 for p in P for w in p['waypoints'])
    print(f"{f[:54]:56} spawns<5m {sp:2d}  waypoints<5m {wp:3d}  closest {min(math.dist(q[:2], G) for p in P for q in [p['pos']] + p['waypoints']):.1f} m")
