# T023 (jazz): "blocked weave" moments for base_bc from the T022 sessions (read-only).
# Per 0.1 s sample (sim time, from reset+0.3 s to end-0.02 s):
#   blocked = peds within 0.7 m of the straight robot->goal segment, 0 < along <= min(4 m, dist to goal)
#   detour  = angle between robot velocity (position difference over +-0.2 s, world frame) and direction to goal
#   closest = min robot-ped centre distance; speed = |velocity|
# Moment: maximal run of samples with blocked >= 2 AND speed > 0.25 AND no contact sample within [t-1 s, t+3 s]
#   (gaps <= 0.3 s with blocked < 2 merged if moving and contact-safe), lasting >= 1.5 s,
#   max detour >= 25 deg in the run, closest > 0.55 m from t1-1 s to t2+3 s, episode result GOAL (T022 metrics.csv).
#   score = max blocked * duration.
# usage: python3 blocked.py <out_dir>   (inside il_aditya)
import sys, os, math, csv, ast, bisect
sys.path.insert(0, "/root/arena_ws/src/planners/dynamic_gap/il_tools")
import il_bags
R = "/root/il_data/base_bc_explore/"; OUT = sys.argv[1]
SUITES = ["il_crowd_v1", "il_crowd_v2", "il_kept_v2", "il_dgap_fail_v2"]
def sess(s):
    G = R + s + "/il_gap_selection/"
    return [G + x for x in sorted(os.listdir(G)) if x.startswith("dgap_")][0]
TL, MO = [], []
for s in SUITES:
    d = sess(s); met = {int(r["episode"]): r for r in csv.DictReader(open(R + s + "/metrics.csv"))}
    v0 = float(open(R + s + "/video/video_start_wall.txt").read())
    ev = il_bags.load_episode_events(d); sp = il_bags.episode_spans(ev)
    info = {int(e["episode"]): e for e in ev if e.get("event") == "reset"}
    begin = {int(e["episode"]): e for e in ev if e.get("event") == "begin"}
    odom, peds = [], []
    for topic, m, t in il_bags.read_messages(d, ["/rto/odom", "/pedsim_simulator/pedsim_agents_data"]):
        t = t.to_sec()
        if topic.endswith("odom"):
            p = m.pose.pose.position; odom.append((t, p.x, p.y))
        else:
            peds.append((t, [(a.pose.position.x, a.pose.position.y) for a in m.agent_states]))
    ot = [o[0] for o in odom]; pt = [p[0] for p in peds]
    def at(T, tt, X):
        i = bisect.bisect_right(T, tt) - 1; return X[max(i, 0)]
    def vid(e, simt):
        r = info[e]; b = begin.get(e + 1)
        ws, ss = float(r["wall_time"]), float(r["sim_time"])
        if b is None: return ""
        we, se = float(b["wall_time"]), float(b["sim_time"])
        return round(ws + (simt - ss) * (we - ws) / max(se - ss, 1e-6) - v0, 2)
    for e, (a, b) in sorted(sp.items()):
        if b is None: b = ot[-1]
        st = info[e]["stage"]; goal = ast.literal_eval(info[e]["goal"]); res = met[e]["result"]; npeds = met[e]["peds_in_sim"]
        S = []; t = a + 0.3
        while t < b - 0.02:
            o = at(ot, t, odom); P = at(pt, t, peds)[1]
            o1 = at(ot, max(t - 0.2, a), odom); o2 = at(ot, min(t + 0.2, b - 0.02), odom)
            dtv = max(o2[0] - o1[0], 1e-3); vx, vy = (o2[1] - o1[1]) / dtv, (o2[2] - o1[2]) / dtv; spd = math.hypot(vx, vy)
            gx, gy = goal[0] - o[1], goal[1] - o[2]; gd = math.hypot(gx, gy); ux, uy = gx / max(gd, 1e-6), gy / max(gd, 1e-6)
            L = min(4.0, gd); blk = 0; cl = 99
            for x, y in P:
                dx, dy = x - o[1], y - o[2]; cl = min(cl, math.hypot(dx, dy))
                al = dx * ux + dy * uy; pe = abs(-dx * uy + dy * ux)
                if 0 < al <= L and pe <= 0.7: blk += 1
            det = math.degrees(math.acos(max(-1, min(1, (vx * ux + vy * uy) / spd)))) if spd > 0.05 else float("nan")
            S.append(dict(suite=s, episode=e, stage=st, t_s=round(t - a, 2), blocked=blk, detour_deg=round(det, 1) if det == det else "",
                          speed=round(spd, 3), closest=round(cl, 3), goal_dist=round(gd, 2)))
            t += 0.1
        TL.extend(S)
        n = len(S); con = [x["closest"] <= 0.55 for x in S]
        def safe(i):  # no contact sample in [t-1, t+3]
            t = S[i]["t_s"]; return not any(con[j] for j in range(max(0, i - 10), min(n, i + 31)) if t - 1.0 <= S[j]["t_s"] <= t + 3.0)
        ok_ = [S[i]["speed"] > 0.25 and safe(i) for i in range(n)]
        runs = []
        for i, x in enumerate(S):
            if x["blocked"] >= 2 and ok_[i]:
                # merge gaps <= 0.3 s only if the gap samples are moving and contact-safe
                if runs and x["t_s"] - S[runs[-1][1]]["t_s"] <= 0.31 and all(ok_[j] for j in range(runs[-1][1], i)): runs[-1][1] = i
                else: runs.append([i, i])
        for i1, i2 in runs:
            W = S[i1:i2 + 1]; t1, t2 = W[0]["t_s"], W[-1]["t_s"]; dur = round(t2 - t1, 1)
            dets = [x["detour_deg"] for x in W if x["detour_deg"] != ""]
            C = [x["closest"] for x in S if t1 - 1.0 <= x["t_s"] <= t2 + 3.0]
            mb = max(x["blocked"] for x in W); md = max(dets) if dets else 0
            ok = dict(dur=dur >= 1.5, moving=min(x["speed"] for x in W) > 0.25, detour=md >= 25, nocontact=min(C) > 0.55, goal=res == "GOAL")
            MO.append(dict(suite=s, episode=e, stage=st, peds=npeds, result=res, t_start=t1, t_end=t2, duration_s=dur, max_blocked=mb,
                mean_blocked=round(sum(x["blocked"] for x in W) / len(W), 1), max_detour_deg=md, min_speed=min(x["speed"] for x in W),
                closest_win_m=round(min(C), 3), score=round(mb * dur, 1), passes=all(ok.values()),
                fails=" ".join(k for k, v in ok.items() if not v), video_t_start=vid(e, a + t1), video_t_end=vid(e, a + t2),
                video_ep_start=vid(e, a), video_ep_end=vid(e, b)))
    print(s, d, len(MO))
def wr(p, R_):
    w = csv.DictWriter(open(p, "w"), fieldnames=list(R_[0])); w.writeheader(); w.writerows(R_)
wr(OUT + "/blocked_timeline.csv", TL)
MO.sort(key=lambda m: (not m["passes"], -m["score"]))
wr(OUT + "/all_runs.csv", MO)
P = [m for m in MO if m["passes"]]
print(len(MO), "blocked runs,", len(P), "pass all criteria")
for m in P[:15]: print({k: m[k] for k in ['suite','stage','t_start','t_end','duration_s','max_blocked','mean_blocked','max_detour_deg','min_speed','closest_win_m','score','video_t_start','video_t_end']})
