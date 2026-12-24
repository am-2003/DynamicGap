"""T035: the same metrics on the summer run, 30 s from each scenario's t0 (3 Hz recorder; ped velocity from positions)."""
import json, pickle, sys, glob, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from t035_metrics import metrics
S = pickle.load(open(sys.argv[1], "rb"))
for mp in sorted(glob.glob(os.path.join(sys.argv[2], "*.meta.json"))):
    m = json.load(open(mp)); t0 = m["sim_time_t0_s"]; e = m["episode"]
    ss = [s for s in S if s["ep"] == e and s["peds"] and s["t"] >= t0 - 0.01]
    odom = [(s["t"] - t0, s["x"], s["y"]) for s in ss]
    peds = []
    for a, b in zip(ss, ss[1:]):
        dt = b["t"] - a["t"]
        peds.append((a["t"] - t0, [(p["position"][0], p["position"][1],
                     (b["peds"][k]["position"][0] - p["position"][0]) / dt, (b["peds"][k]["position"][1] - p["position"][1]) / dt)
                     for k, p in a["peds"].items() if k in b["peds"]]))
    r = metrics(odom, peds, m["goal"])
    print(m["moment"], "ep", e, "t0", t0, "episode ends at +%.1f s" % (ss[-1]["t"] - t0), json.dumps(r))
