"""T035: per-episode timeline (every sample ~0.33 s) of robot progress and ped density, summer run."""
import sys, math, pickle
S = pickle.load(open(sys.argv[1], "rb"))
eps = [int(e) for e in sys.argv[2].split(",")]
X0, X1, Y0, Y1 = 0.05*20, 30.0, 1.0, 23.5   # approx free room in gru_learn (map.png)
def wall(x, y): return min(x - X0, X1 - x, y - Y0, Y1 - y)
for e in eps:
    ss = [s for s in S if s["ep"] == e and s["peds"]]
    g = ss[0]["goal"]; t0 = ss[0]["t"]
    print("== ep %d  t0 %.2f  goal %s" % (e, t0, g[:2]))
    for i, s in enumerate(ss):
        j = max(0, i - 3); p = ss[j]
        sp = math.hypot(s["x"]-p["x"], s["y"]-p["y"]) / max(1e-3, s["t"]-p["t"])
        d = sorted(math.hypot(a["position"][0]-s["x"], a["position"][1]-s["y"]) for a in s["peds"].values())
        n15 = sum(x < 1.5 for x in d); n3 = sum(x < 3 for x in d)
        dg = math.hypot(g[0]-s["x"], g[1]-s["y"])
        print("%7.1f +%5.1f (%5.2f,%5.2f) sp %.2f dg %5.2f n1.5 %d n3 %2d min %.2f wall %.1f" % (s["t"], s["t"]-t0, s["x"], s["y"], sp, dg, n15, n3, d[0], wall(s["x"], s["y"])))
