# T039b (jazz): extract per-episode robot + pedestrian tracks (10 Hz) and the map from the session bags
# used in T038, so the heatmap plots never touch the bags again.
# usage (in il_aditya): python3 extract_tracks.py <episodes.csv> <out.pkl> <session_root> [<session_root> ...]
#   episodes.csv = T038 table (run, stage, episode, session, reset_sim_time, end_sim_time ...)
# Same time window as T038 scoring: reset+0.3 s .. end-0.02 s.
import sys, os, csv, glob, math, bisect, pickle
import numpy as np
sys.path.insert(0, "/root/arena_ws/src/planners/dynamic_gap/il_tools")
import il_bags

epf, outp, roots = sys.argv[1], sys.argv[2], sys.argv[3:]
EP = list(csv.DictReader(open(epf)))
DT = 0.1

def find_session(name):
    for r in roots:
        g = glob.glob(os.path.join(r, "**", name), recursive=True)
        if g: return g[0]
    raise SystemExit("session not found: " + name)

out = {"episodes": {}, "maps": {}, "events": {}}
for sess in sorted(set(e["session"] for e in EP)):
    d = find_session(sess); print("session", sess, d, flush=True)
    cache = "%s.%s.part" % (outp, sess)
    if os.path.exists(cache):  # per-session cache from an earlier (interrupted) run
        part = pickle.load(open(cache, "rb")); out["maps"].update(part["maps"]); out["episodes"].update(part["episodes"])
        print("  from cache", cache, flush=True); continue
    keys0 = set(out["episodes"])
    rows = [e for e in EP if e["session"] == sess]
    odom, peds, mp = [], [], None
    nextp = -1.0
    for topic, m, t in il_bags.read_messages(d, ["/rto/odom", "/pedsim_simulator/pedsim_agents_data", "/map"]):
        t = t.to_sec()
        if topic == "/map":
            if mp is None:
                i = m.info
                mp = dict(grid=np.array(m.data, dtype=np.int8).reshape(i.height, i.width), res=i.resolution,
                          ox=i.origin.position.x, oy=i.origin.position.y)
        elif topic.endswith("odom"):
            p = m.pose.pose.position; odom.append((t, p.x, p.y))
        elif t >= nextp:  # peds at 50 Hz -> 10 Hz
            nextp = t + DT - 1e-3
            peds.append((t, np.array([(a.pose.position.x, a.pose.position.y) for a in m.agent_states], dtype=np.float32),
                         [a.id for a in m.agent_states]))
    O = np.array(odom); ot = O[:, 0]; pt = np.array([p[0] for p in peds])
    out["maps"][sess] = mp
    ev = {int(r["episode"]): r for r in il_bags.load_episode_events(d) if r.get("event") == "reset"}
    for e in rows:
        a, b = float(e["reset_sim_time"]), float(e["end_sim_time"])
        ts = np.arange(a + 0.3, b - 0.02, DT)
        rx = np.interp(ts, ot, O[:, 1]); ry = np.interp(ts, ot, O[:, 2])
        j = np.clip(np.searchsorted(pt, ts, side="right") - 1, 0, len(peds) - 1)
        P = [peds[k][1] for k in j]
        n = max(len(p) for p in P)
        PA = np.full((len(ts), n, 2), np.nan, dtype=np.float32)
        for i, p in enumerate(P):
            if len(p): PA[i, :len(p)] = p
        nempty = sum(1 for p in P if not len(p))
        if nempty: print("  note: %s %s ep%s has %d empty ped frames of %d" % (e["run"], e["stage"], e["episode"], nempty, len(P)), flush=True)
        r = ev[int(e["session_episode"])]
        key = (e["run"], e["stage"], int(e["episode"]))
        out["episodes"][key] = dict(t=(ts - a).astype(np.float32), robot=np.stack([rx, ry], 1).astype(np.float32), peds=PA,
                                    start=eval(r["start"])[:2], goal=eval(r["goal"])[:2], session=sess,
                                    scenario=e["scenario"])
    pickle.dump(dict(maps={sess: mp}, episodes={k: v for k, v in out["episodes"].items() if k not in keys0}),
                open(cache, "wb"), protocol=4)
    print("  episodes", len(rows), "odom", len(odom), "ped frames", len(peds), flush=True)
pickle.dump(out, open(outp, "wb"), protocol=4)
print("wrote", outp, os.path.getsize(outp) // 1024, "KB")
