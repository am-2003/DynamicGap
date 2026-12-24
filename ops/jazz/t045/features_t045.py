# T045 (jazz): per-contact features from contacts_raw_t045.pkl (bag contacts) + approach type.
# Velocities are finite differences of positions over 1 s (sim time), NOT the pedsim twist field
# (the twist reads ~0.22 m/s while peds really move 0.36 m/s on jazz / 0.52 m/s on sunstreaker in sim time).
# usage (container): python3 features_t045.py contacts_raw_t045.pkl manifest_t045.csv out_features.csv
import sys, csv, math, pickle, ast
import numpy as np

raw, man, outp = sys.argv[1:4]
D = pickle.load(open(raw, "rb"))
M = list(csv.DictReader(open(man)))
BOX_R, BOX_N, CROWD_R, CROWD_N, OPEN_DEG = 1.5, 3, 3.0, 8, 180.0  # T039b definitions


def wrap(a):
    return (a + math.pi) % (2 * math.pi) - math.pi


def surrounded(rel, n_min):
    if len(rel) < n_min:
        return False
    ang = np.sort(np.arctan2(rel[:, 1], rel[:, 0]))
    gaps = np.diff(np.concatenate([ang, [ang[0] + 2 * math.pi]]))
    return math.degrees(gaps.max()) < OPEN_DEG


def robot_at(d, T):
    o = d["odom"]; i = min(range(len(o)), key=lambda j: abs(o[j][0] - T)); return o[i]


def robot_vel(d, T, dt=1.0):
    a, b = robot_at(d, T - dt), robot_at(d, T)
    return ((b[1] - a[1]) / max(b[0] - a[0], 1e-3), (b[2] - a[2]) / max(b[0] - a[0], 1e-3))


def peds_at(d, T):
    f = min(d["peds"], key=lambda f: abs(f[0] - T)); return f[0], {a[0]: a for a in f[1]}


def ped_xy(d, T, pid):
    t, P = peds_at(d, T); a = P.get(pid); return None if a is None else (a[1], a[2])


def ped_vel(d, T, pid, dt=1.0):
    a, b = ped_xy(d, T - dt, pid), ped_xy(d, T, pid)
    if a is None or b is None:
        return (0.0, 0.0)
    ta, _ = peds_at(d, T - dt); tb, _ = peds_at(d, T)
    return ((b[0] - a[0]) / max(tb - ta, 1e-3), (b[1] - a[1]) / max(tb - ta, 1e-3))


def seg_dist(p, a, b):
    ax, ay = a; bx, by = b; dx, dy = bx - ax, by - ay; L2 = dx * dx + dy * dy
    t = 0 if L2 < 1e-12 else max(0, min(1, ((p[0] - ax) * dx + (p[1] - ay) * dy) / L2))
    return math.hypot(p[0] - ax - t * dx, p[1] - ay - t * dy)


def approach(rv, pv, rel_b, rspd_recent, pspd):
    """rv, pv: robot/ped velocity (map) 1.5 s before contact; rel_b: bearing of the ped in the robot's
    motion frame at that time (rad, + = left); returns approach type."""
    rs, ps = math.hypot(*rv), math.hypot(*pv)
    if rspd_recent < 0.10 and ps >= 0.08:
        return "ped into stopped robot"
    if ps < 0.08:
        return "robot into slow/standing ped"
    d = abs(wrap(math.atan2(pv[1], pv[0]) - math.atan2(rv[1], rv[0]))) if rs > 0.05 else None
    if d is None:
        return "ped into stopped robot"
    if d > math.radians(135):
        return "head-on"
    if d < math.radians(45):
        ahead = abs(rel_b) < math.pi / 2
        if ahead and rs > ps:
            return "overtaking (robot from behind)"
        if (not ahead) and ps > rs:
            return "ped from behind"
        return "robot into slow/standing ped" if ahead else "ped from behind"
    # crossing: which side the ped comes from (in the robot's frame)
    return "crossing from left" if rel_b > 0 else "crossing from right"


rows = []
for r in M:
    c = r["cid"]
    base = {k: r[k] for k in ("cid", "src", "run", "stage", "episode", "session_episode", "contact", "t", "length_s",
                              "ped_id", "other_peds", "min_m")}
    if c not in D:
        base["bag"] = "no bag"; rows.append(base); continue
    d = D[c]; T0 = d["T0"]; pid = r["ped_id"]
    o = robot_at(d, T0); start = ast.literal_eval(d["start"]); goal = ast.literal_eval(d["goal"])
    rv0 = robot_vel(d, T0, 0.5); rspd = math.hypot(*rv0)
    # holonomic robot (odom yaw stays constant): heading = direction of motion; if it is nearly
    # stopped at contact, the direction it last moved in (velocity over [T0-3, T0-1])
    rvh = robot_vel(d, T0 - 1.0, 2.0)
    rhead = math.atan2(rv0[1], rv0[0]) if rspd > 0.15 else math.atan2(rvh[1], rvh[0])
    # robot path length from the start of the window is not the whole path; use straight distance + path in window
    rv15 = robot_vel(d, T0 - 0.5, 2.0); rs15 = math.hypot(*rv15)  # mean velocity over [T0-2.5, T0-0.5]
    pv0 = ped_vel(d, T0, pid, 1.0); pv15 = ped_vel(d, T0 - 0.5, pid, 2.0)
    pspd = math.hypot(*pv0); phead = math.atan2(pv0[1], pv0[0])
    p15 = ped_xy(d, T0 - 1.5, pid); o15 = robot_at(d, T0 - 1.5)
    mh = math.atan2(rv15[1], rv15[0]) if rs15 > 0.05 else rhead
    rel = (p15[0] - o15[1], p15[1] - o15[2]) if p15 else (0, 0)
    rel_b = wrap(math.atan2(rel[1], rel[0]) - mh)
    # contact side at contact start, in the robot's body frame (yaw)
    p0 = ped_xy(d, T0, pid); cb = wrap(math.atan2(p0[1] - o[2], p0[0] - o[1]) - rhead) if p0 else 0.0
    side = "front" if abs(cb) < math.radians(45) else "rear" if abs(cb) > math.radians(135) else ("left" if cb > 0 else "right")
    # robot speeds over the last 3 s
    sp = [math.hypot(x[4], x[5]) for x in d["odom"] if T0 - 3 <= x[0] <= T0]
    rmin3, rmean3 = (min(sp), float(np.mean(sp))) if sp else ("", "")
    rrecent = float(np.mean([math.hypot(x[4], x[5]) for x in d["odom"] if T0 - 1.0 <= x[0] <= T0] or [0]))
    typ = approach(rv15, pv15, rel_b, rrecent, math.hypot(*pv15))
    # peds near, boxed in / crowd (T039b), at contact and over the 3 s before
    _, P0 = peds_at(d, T0)
    xy = np.array([[a[1], a[2]] for a in P0.values()]); dd = np.hypot(xy[:, 0] - o[1], xy[:, 1] - o[2])
    n15, n3 = int((dd <= 1.5).sum()), int((dd <= 3.0).sum())
    box_now = surrounded(xy[dd <= BOX_R] - [o[1], o[2]], BOX_N)
    box3 = crowd3 = False; nmax15 = 0
    for f in d["peds"]:
        if not (T0 - 3 <= f[0] <= T0):
            continue
        ro = robot_at(d, f[0]); q = np.array([[a[1], a[2]] for a in f[1]]); di = np.hypot(q[:, 0] - ro[1], q[:, 1] - ro[2])
        box3 |= surrounded(q[di <= BOX_R] - [ro[1], ro[2]], BOX_N); crowd3 |= surrounded(q[di <= CROWD_R] - [ro[1], ro[2]], CROWD_N)
        nmax15 = max(nmax15, int((di <= 1.5).sum()))
    # gap switches in the 3 s before
    sw_true = ""
    if d["samples"]:
        ids = [(s[2], s[3]) for s in d["samples"] if T0 - 3 <= s[0] <= T0 and s[2] is not None]
        sw_true = sum(1 for a, b in zip(ids, ids[1:]) if a != b and -1 not in a and -1 not in b)
    # proxy from the executed trajectory: its end direction (map frame) turning > 45 deg between commits
    dirs = []
    for (ts, fr, pts) in d["trajs"]:
        if not (T0 - 3 <= ts <= T0) or len(pts) < 2:
            continue
        ro = robot_at(d, ts); ex, ey = pts[-1]
        if math.hypot(ex, ey) < 0.3:
            continue
        dirs.append(wrap(math.atan2(ey, ex) + ro[3]))
    sw_proxy = sum(1 for a, b in zip(dirs, dirs[1:]) if abs(wrap(b - a)) > math.radians(45))
    # global plan 2 s before vs that ped's position then
    Tp = T0 - 2.0; pl = [p for p in d["plans"] if p[0] <= Tp and p[2]]
    plan_d = ""
    if pl:
        pts = pl[-1][2]; pp = ped_xy(d, Tp, pid)
        if pp:
            plan_d = min(seg_dist(pp, pts[i], pts[i + 1]) for i in range(len(pts) - 1)) if len(pts) > 1 else math.hypot(pp[0] - pts[0][0], pp[1] - pts[0][1])
    # path length of the robot within the window up to T0 (diagnostic) and heading change over 3 s
    v3 = robot_vel(d, T0 - 2.0, 1.0)
    h3 = math.atan2(v3[1], v3[0]) if math.hypot(*v3) > 0.15 else rhead
    base.update(bag="yes", T0_sim=round(T0, 2), robot_x=round(o[1], 2), robot_y=round(o[2], 2),
                dist_from_start=round(math.hypot(o[1] - start[0], o[2] - start[1]), 2),
                dist_to_goal=round(math.hypot(o[1] - goal[0], o[2] - goal[1]), 2),
                robot_speed=round(rspd, 2), robot_heading_deg=round(math.degrees(rhead)),
                robot_speed_min3s=round(rmin3, 2), robot_speed_mean3s=round(rmean3, 2),
                robot_turn3s_deg=round(math.degrees(wrap(rhead - h3))),
                ped_speed=round(pspd, 2), ped_heading_deg=round(math.degrees(phead)),
                rel_heading_deg=round(math.degrees(wrap(phead - rhead))) if pspd > 0.05 else "",
                ped_bearing_1p5s_deg=round(math.degrees(rel_b)), robot_speed_1s=round(rrecent, 2),
                rel_heading_window_deg=round(math.degrees(wrap(math.atan2(pv15[1], pv15[0]) - mh))) if rs15 > 0.05 else "", contact_side=side,
                approach=typ, peds_1p5m=n15, peds_3m=n3, peds_1p5m_max3s=nmax15,
                boxed_in_now=int(box_now), boxed_in_3s=int(box3), crowd_3s=int(crowd3),
                gap_switches_3s=sw_true if sw_true != "" else "n/a", traj_switches_proxy_3s=sw_proxy,
                plan_to_ped_m_2s=round(plan_d, 2) if plan_d != "" else "",
                plan_within_0p5_2s=(int(plan_d <= 0.5) if plan_d != "" else ""))
    rows.append(base)
F = []
for r in rows:
    for k in r:
        if k not in F:
            F.append(k)
with open(outp, "w") as f:
    w = csv.DictWriter(f, fieldnames=F); w.writeheader(); w.writerows(rows)
print("wrote", outp, len(rows))
