# T039 (jazz): v2 of the T038 contact clips. Same frames/encoding/window as T038 plus:
#  - DynamicGap's executed trajectory (remaining part; its first point is the next waypoint, the robot pose is prepended) (/rto/curr_exec_dg_traj, ns currentTraj, rto/base_link -> world with the odom pose
#    at the marker's bag time), drawn thick green; the global plan (/rto/move_base_flex/NavfnROS/plan) thin dotted.
#  - candidate trajectories + base-BC softmax %: only if the session recorded /rto/manual_gap_sample (il_bags candidates).
#    The Ewan-replication sessions (jazz Dec 22, sunstreaker Dec 3 build) did not, so the clip says
#    "candidates/softmax: not recorded in this bag" and draws none (see T039 report).
#  - overlay: machine, run, environment (50ped_daniel vN = scenario), episode, sim time, min ped distance, robot speed.
# usage (in il_aditya): python3 render_contact_clip_v2.py <scores_dir> <clips_dir> <session_root> [<session_root> ...]
import sys, os, csv, glob, math, bisect, subprocess, ast
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle
import rosbag, rospy, yaml

CONTACT_M, PED_R, FPS, W, H = 0.55, 0.225, 20, 720, 540
MACHINE = {"jazz_ff0": "jazz", "sun_ff03": "sunstreaker", "sun_ff0": "sunstreaker"}
RUN_LABEL = {"jazz_ff0": "pedsim force factor 0 (real 0)",
             "sun_ff03": "pedsim force factor 0 -> 0.3 (fallback)",
             "sun_ff0": "pedsim force factor 0 (patched to 0.0)"}
SAMPLE_TOPIC, TRAJ_TOPIC, PLAN_TOPIC = "/rto/manual_gap_sample", "/rto/curr_exec_dg_traj", "/rto/move_base_flex/NavfnROS/plan"

def yaw_of(q): return math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y * q.y + q.z * q.z))

def has_topic(d, topic):
    for p in bags(d):
        with rosbag.Bag(p) as b:
            if topic in b.get_type_and_topic_info().topics: return True
    return False

scores, clipd, roots = sys.argv[1], sys.argv[2], sys.argv[3:]
only = os.environ.get("ONLY", "")  # optional substring filter on clip name
os.makedirs(clipd, exist_ok=True); os.makedirs(os.path.join(clipd, "stills"), exist_ok=True)
EP = list(csv.DictReader(open(os.path.join(scores, "episodes.csv"))))
CT = list(csv.DictReader(open(os.path.join(scores, "contacts.csv"))))

def find_session(name):
    for r in roots:
        g = glob.glob(os.path.join(r, "**", name), recursive=True)
        if g: return g[0]
    raise SystemExit("session not found: " + name)

def bags(d): return sorted(glob.glob(os.path.join(d, "session_*.bag")), key=lambda p: int(p.rsplit("_", 1)[1][:-4]))

def read(d, topics, t0=None, t1=None):
    for p in bags(d):
        with rosbag.Bag(p) as b:
            if t1 is not None and b.get_start_time() > t1: continue
            if t0 is not None and b.get_end_time() < t0: continue
            kw = {}
            if t0 is not None: kw = dict(start_time=rospy.Time.from_sec(max(t0, 0.001)), end_time=rospy.Time.from_sec(t1))
            for x in b.read_messages(topics=topics, **kw): yield x

_map = {}
def load_map(d):
    if d in _map: return _map[d]
    m = None
    for _, msg, _ in read(d, ["/map"]): m = msg; break
    if m is None: _map[d] = None; return None
    i = m.info; g = np.array(m.data, dtype=np.int16).reshape(i.height, i.width)
    ext = (i.origin.position.x, i.origin.position.x + i.width * i.resolution,
           i.origin.position.y, i.origin.position.y + i.height * i.resolution)
    _map[d] = (g, ext); return _map[d]

def robot_radius(d):
    try:
        p = yaml.safe_load(open(os.path.join(d, "params.yaml"))) or {}
        v = (p.get("rto") or {}).get("robot_radius", p.get("robot_radius"))
        if v is not None: return float(v)
    except Exception: pass
    return 0.225

stills = []
for e in EP:
    if int(e["contacts"]) == 0: continue
    name = "%s_%s_ep%02d" % (e["run"], e["stage"], int(e["episode"]))
    if only and only not in name: continue
    cs = [c for c in CT if c["run"] == e["run"] and c["session_episode"] == e["session_episode"] and c["stage"] == e["stage"]]
    d = find_session(e["session"]); a, b = float(e["reset_sim_time"]), float(e["end_sim_time"])
    tf0 = float(cs[0]["t"]); tl = max(float(c["t_end"]) for c in cs)
    w0, w1 = max(0.3, tf0 - 6.0), min(b - a - 0.02, tl + 3.0)  # episode-relative
    rr = robot_radius(d)
    ev = [r for r in csv.DictReader(open(os.path.join(d, "episodes.csv"))) if r["event"] == "reset" and r["episode"] == e["session_episode"]]
    goal = ast.literal_eval(ev[0]["goal"])[:2]
    # data (with 3 s of history before the window for trails)
    odom, peds, yaws, trajs, plans = [], [], [], [], []
    cands_ok = has_topic(d, SAMPLE_TOPIC)
    if cands_ok: raise SystemExit("candidate topic present in %s: candidate/softmax drawing not implemented for it yet" % d)
    for tp, m, t in read(d, ["/rto/odom", "/pedsim_simulator/pedsim_agents_data", TRAJ_TOPIC, PLAN_TOPIC], a + w0 - 3.2, a + w1 + 0.1):
        t = t.to_sec() - a
        if tp.endswith("odom"):
            p, v = m.pose.pose.position, m.twist.twist.linear; odom.append((t, p.x, p.y, math.hypot(v.x, v.y)))
            yaws.append(yaw_of(m.pose.pose.orientation))
        elif tp == TRAJ_TOPIC:
            for mk in m.markers:
                if mk.ns == "currentTraj" and mk.action == 0 and mk.points: trajs.append((t, [(0.0, 0.0)] + [(q.x, q.y) for q in mk.points]))  # from the robot
        elif tp == PLAN_TOPIC:
            if m.poses: plans.append((t, np.array([(q.pose.position.x, q.pose.position.y) for q in m.poses[::4]])))
        else:
            peds.append((t, {s.id: (s.pose.position.x, s.pose.position.y) for s in m.agent_states}))
    ot = [o[0] for o in odom]; pt = [p[0] for p in peds]; tt = [x[0] for x in trajs]; plt_t = [x[0] for x in plans]
    def world_traj(k):  # currentTraj is in rto/base_link at its publish time
        tk, pts = trajs[k]; io = max(0, bisect.bisect_right(ot, tk) - 1); x0, y0 = odom[io][1:3]; c, s_ = math.cos(yaws[io]), math.sin(yaws[io])
        return np.array([(x0 + c * px - s_ * py, y0 + s_ * px + c * py) for px, py in pts])
    env = "50ped_daniel %s = %s" % (e["stage"], e["scenario"].replace(".json", ""))
    O = np.array([o[1:3] for o in odom if w0 - 0.1 <= o[0] <= w1 + 0.1])
    cx0, cx1 = O[:, 0].min() - 3.5, O[:, 0].max() + 3.5; cy0, cy1 = O[:, 1].min() - 3.5, O[:, 1].max() + 3.5
    # fixed 4:3 crop around the window's robot path
    cxm, cym = (cx0 + cx1) / 2, (cy0 + cy1) / 2; sw = max(cx1 - cx0, (cy1 - cy0) * 4 / 3, 8.0); sh = sw * 3 / 4
    mp = load_map(d)
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100)
    ax = fig.add_axes([0.0, 0.0, 1.0, 0.82]); axi = fig.add_axes([0.765, 0.015, 0.23, 0.23])
    out = os.path.join(clipd, name + ".mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H),
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", os.environ.get("CRF", "26"),
                           "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    T1 = fig.text(0.01, 0.965, "", fontsize=10.5, weight="bold", va="center")
    T2 = fig.text(0.01, 0.92, "", fontsize=8.5, va="center")
    T4 = fig.text(0.01, 0.88, "", fontsize=8.5, va="center")
    fig.text(0.008, 0.012, "thick green = DynamicGap's executed trajectory (/rto/curr_exec_dg_traj)   dotted = global plan\n"
             "candidate trajectories + base BC softmax %: NOT RECORDED in this bag (no /rto/manual_gap_sample)",
             fontsize=7.5, va="bottom", bbox=dict(fc="white", ec="0.6", alpha=0.85, pad=2))
    T3 = fig.text(0.985, 0.90, "CONTACT", fontsize=15, weight="bold", color="white", ha="right", va="center",
                  bbox=dict(fc="red", ec="none", pad=3))
    nfr = int(round((w1 - w0) * FPS)) + 1; still_done = False
    for k in range(nfr):
        t = w0 + k / FPS
        i = max(0, bisect.bisect_right(ot, t) - 1); rx, ry, rv = odom[i][1:]
        j = max(0, bisect.bisect_right(pt, t) - 1); P = peds[j][1] if peds else {}
        # distance as the scorer pairs it: ped sample vs the latest odom at the ped sample's time
        io = max(0, bisect.bisect_right(ot, peds[j][0]) - 1) if peds else i
        dist = {pid: math.hypot(x - odom[io][1], y - odom[io][2]) for pid, (x, y) in P.items()}
        dmin = min(dist.values()) if dist else float("nan"); incontact = dmin <= CONTACT_M
        for A in (ax, axi): A.cla()
        for A, full in ((ax, False), (axi, True)):
            if mp is not None:
                g, ext = mp
                A.imshow(np.where(g > 50, 0.25, np.where(g < 0, 0.85, 1.0)), origin="lower", extent=ext, cmap="gray", vmin=0, vmax=1,
                         interpolation="nearest")
                A.add_patch(Rectangle((ext[0], ext[2]), ext[1] - ext[0], ext[3] - ext[2], fill=False, ec="k", lw=1.5 if not full else 0.8))
            A.set_aspect("equal"); A.set_xticks([]); A.set_yticks([])
        ax.set_xlim(cxm - sw / 2, cxm + sw / 2); ax.set_ylim(cym - sh / 2, cym + sh / 2)
        if mp is not None: axi.set_xlim(mp[1][0], mp[1][1]); axi.set_ylim(mp[1][2], mp[1][3])
        axi.add_patch(Rectangle((cxm - sw / 2, cym - sh / 2), sw, sh, fill=False, ec="tab:orange", lw=0.8))
        # ped trails (1 s) and discs
        j0 = bisect.bisect_left(pt, t - 1.0)
        for pid, (x, y) in P.items():
            tr = np.array([peds[q][1][pid] for q in range(j0, j + 1, 3) if pid in peds[q][1]] + [(x, y)])
            red = dist[pid] <= CONTACT_M
            ax.plot(tr[:, 0], tr[:, 1], "-", color="red" if red else "0.55", lw=1, alpha=0.7)
            ax.add_patch(Circle((x, y), PED_R, fc="red" if red else "0.6", ec="k", lw=0.5, zorder=3))
            axi.add_patch(Circle((x, y), 0.3, fc="red" if red else "0.5", ec="none"))
        # global plan (latest), DynamicGap's executed trajectory (latest tick)
        kp = bisect.bisect_right(plt_t, t) - 1
        if kp >= 0: ax.plot(plans[kp][1][:, 0], plans[kp][1][:, 1], ":", color="0.35", lw=1.0, zorder=2)
        kt = bisect.bisect_right(tt, t) - 1
        if kt >= 0 and t - tt[kt] < 1.0:
            wt = world_traj(kt); ax.plot(wt[:, 0], wt[:, 1], "-", color="limegreen", lw=4, solid_capstyle="round", zorder=5.5, alpha=0.9)
            ax.plot(wt[-1:, 0], wt[-1:, 1], "o", color="darkgreen", ms=4, zorder=5.6)
        # robot trail (3 s), disc, 0.55 m circle
        i0 = bisect.bisect_left(ot, max(t - 3.0, 0.05))  # not across the reset; tr = np.array([o[1:3] for o in odom[i0:i + 1]] or [(rx, ry)])
        ax.plot(tr[:, 0], tr[:, 1], "-", color="tab:blue", lw=1.5, alpha=0.8)
        ax.add_patch(Circle((rx, ry), rr, fc="tab:blue", ec="navy", lw=0.8, zorder=4))
        ax.add_patch(Circle((rx, ry), CONTACT_M, fill=False, ec="tab:blue", ls="--", lw=1, zorder=4))
        for A, s in ((ax, 300), (axi, 60)):
            A.scatter([goal[0]], [goal[1]], marker="*", s=s, c="gold", edgecolors="k", linewidths=0.6, zorder=5)
        axi.add_patch(Circle((rx, ry), 0.4, fc="tab:blue", ec="none", zorder=4))
        T1.set_text("%s  |  %s  |  ep %s (session ep %s)  %s" % (MACHINE.get(e["run"], "?"), RUN_LABEL.get(e["run"], e["run"]),
                    e["episode"], e["session_episode"], e["result"]))
        T2.set_text("env: %s" % env)
        T4.set_text("t = %.2f s  (sim %.2f s)   |   min ped %.2f m   |   robot %.2f m/s" % (t, t + a, dmin, rv))
        T3.set_visible(bool(incontact and int(t * 4) % 2 == 0))
        fig.canvas.draw()
        buf = np.asarray(fig.canvas.buffer_rgba())[:, :, :3]
        ff.stdin.write(np.ascontiguousarray(buf).tobytes())
        if not still_done and (t >= tf0 and incontact or t >= tf0 + 0.3):
            fig.savefig(os.path.join(clipd, "stills", name + ".png"), dpi=100); still_done = True
    ff.stdin.close(); ff.wait(); plt.close(fig)
    print(name, "%.1f-%.1f s" % (w0, w1), nfr, "frames", os.path.getsize(out), "bytes", flush=True)
    stills.append(name)

# contact sheet from all stills present
S = sorted(glob.glob(os.path.join(clipd, "stills", "*.png")))
if S and not only:
    nc = 4; nr = math.ceil(len(S) / nc)
    fig, axs = plt.subplots(nr, nc, figsize=(nc * 4.8, nr * 3.75), dpi=100)
    for A in np.atleast_1d(axs).ravel(): A.axis("off")
    for A, p in zip(np.atleast_1d(axs).ravel(), S):
        A.imshow(plt.imread(p)); A.set_title(os.path.basename(p)[:-4] + "  (first contact)", fontsize=9)
    fig.tight_layout(); fig.savefig(os.path.join(clipd, "contact_sheet_v2.jpg"), dpi=80, pil_kwargs=dict(quality=85))
    print("contact sheet", len(S))
