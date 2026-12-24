# T045 (jazz): draft collision scenarios from recorded contacts, with the snapshot tool.
# For each pick: il_snapshot --bag SESSION --episode SE --at (contact t - 5 s) (robot pose then, peds with their
# remaining waypoints, peds 1 s back along their velocity = il_snapshot default lead_s 1.0), then the goal is
# replaced by the robot's position GOAL_PATH_M further along its actual path in the source episode (odom),
# or the episode goal if the rest of the path is shorter. Adds a _comment (source contact, type), like
# Abdel's dean_clusters json. Writes <out>/col_<type>_<env>_<n>.json (+ the snapshot .meta.json beside it).
# usage (container): python3 make_scenarios_t045.py <out_dir>
import sys, os, json, math, subprocess, glob, ast
sys.path.insert(0, "/root/arena_ws/src/planners/dynamic_gap/il_tools")
import il_bags, rosbag, rospy

OUT = sys.argv[1]; LEAD = 5.0; GOAL_PATH_M = 8.0
S = {
    "jazz_ff0": "/root/il_data/ewan_replicate_1222/il_gap_selection/dgap_26-12-22_20-36-14_ewan_50ped_daniel_v2",
    "sun_ff03": "/root/share/ewan_replicate_sunstreaker/ewan_daniel_v3v11/il_gap_selection/dgap_26-12-23_08-52-03_ewan_50ped_daniel_v3",
    "sun_ff0": "/root/share/ewan_replicate_sunstreaker/ewan_daniel_noncomp/il_gap_selection/dgap_26-12-23_10-22-09_ewan_50ped_daniel_v2",
    "jazz_ff0_rec": "/root/il_data/ewan_v6v11_rec/il_gap_selection/dgap_26-12-23_16-01-28_ewan_50ped_daniel_v6",
    "jazz_bc": "/root/il_data/bestcase_nodyn_rec/il_gap_selection/dgap_26-12-24_10-34-47_il_crowd_v5a_035p_mixed_edge_2",
}
# name, type, run, session_episode, contact t (s after reset), ped, cid in contacts_categorised.csv
PICKS = [
    ("col_crowdcross_v11_1", "T1", "jazz_ff0_rec", 18, 24.97, "jazz_ff0_rec_v11_ep08_c1"),
    ("col_crowdcross_v11_2", "T1", "jazz_ff0_rec", 12, 17.56, "jazz_ff0_rec_v11_ep02_c1"),
    ("col_crowdcross_v6_1", "T1", "jazz_ff0_rec", 9, 20.35, "jazz_ff0_rec_v6_ep09_c2"),
    ("col_singlecross_v6_1", "T2", "jazz_ff0_rec", 5, 32.25, "jazz_ff0_rec_v6_ep05_c1"),
    ("col_singlecross_v6_2", "T2", "jazz_ff0_rec", 2, 19.12, "jazz_ff0_rec_v6_ep02_c1"),
    ("col_singlecross_bc5_1", "T2", "jazz_bc", 22, 18.25, "jazz_bestcase_nodyn_il_crowd_v5b_035p_route_scatter_1_ep02_c1"),
    ("col_headon_bc3_1", "T3", "jazz_bc", 10, 36.46, "jazz_bestcase_nodyn_il_crowd_v5a_035p_mixed_edge_1_ep00_c1"),
    ("col_headon_v6_1", "T3", "sun_ff0", None, 26.62, "sun_ff0_v6_ep02_c1"),
    ("col_headon_v3_1", "T3", "sun_ff0", None, 19.81, "sun_ff0_v3_ep04_c1"),
    ("col_samedir_v6_1", "T4", "jazz_ff0", 22, 24.3, "jazz_ff0_v6_ep02_c1"),
    ("col_samedir_v6_2", "T4", "jazz_ff0_rec", 0, 28.89, "jazz_ff0_rec_v6_ep00_c1"),
    ("col_samedir_v11_1", "T4", "sun_ff03", None, 16.45, "sun_ff03_v11_ep01_c1"),
    ("col_stopped_v6_1", "T5", "jazz_ff0", 21, 6.54, "jazz_ff0_v6_ep01_c1"),
    ("col_stopped_v11_1", "T5", "jazz_ff0_rec", 14, 18.22, "jazz_ff0_rec_v11_ep04_c1"),
    ("col_stopped_v11_2", "T5", "sun_ff0", None, 16.12, "sun_ff0_v11_ep03_c1"),
]
TYPES = {"T1": "crowd crossing", "T2": "single ped crossing at speed", "T3": "head-on",
         "T4": "same-direction ped", "T5": "robot stopped/hesitating, ped walks into it"}
man = {}
import csv
for r in csv.DictReader(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "manifest_t045.csv"))):
    man[r["cid"]] = r
os.makedirs(OUT, exist_ok=True)
summary = []
for name, typ, run, se, t, cid in PICKS:
    if se is None:
        se = int(man[cid]["session_episode"])
    assert abs(float(man[cid]["t"]) - t) < 0.02 and int(man[cid]["session_episode"]) == se, cid
    sess = S[run]; at = max(0.5, t - LEAD)
    tmp = os.path.join(OUT, "_snap_" + name); os.makedirs(tmp, exist_ok=True)
    subprocess.run([sys.executable, "/root/arena_ws/src/planners/dynamic_gap/il_tools/il_snapshot", "--bag", sess,
                    "--episode", str(se), "--at", "%.2f" % at, "--out", tmp, "--note", "T045 %s %s" % (typ, cid)],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    snap = sorted(f for f in glob.glob(tmp + "/snap_*.json") if not f.endswith(".meta.json"))[-1]
    sc = json.load(open(snap)); meta = json.load(open(snap[:-5] + ".meta.json"))
    # robot path after the snapshot (odom) up to the episode end
    ev = il_bags.load_episode_events(sess); sp = il_bags.episode_spans(ev)
    a, b = sp[se]; T0 = a + at
    rs = [e for e in ev if e["event"] == "reset" and int(e["episode"]) == se][-1]
    goal_ep = ast.literal_eval(rs["goal"])
    pts = []
    bag = rosbag.Bag(il_bags.bag_files(sess)[0])
    for _, m, tt in bag.read_messages(topics=["/rto/odom"], start_time=rospy.Time.from_sec(T0),
                                       end_time=rospy.Time.from_sec(b if b else T0 + 60)):
        pts.append((m.pose.pose.position.x, m.pose.pose.position.y))
    bag.close()
    L = 0.0; g = None
    for p, q in zip(pts, pts[1:]):
        L += math.hypot(q[0] - p[0], q[1] - p[1])
        if L >= GOAL_PATH_M:
            g = q; break
    src = "robot position %.0f m further along its path" % GOAL_PATH_M
    if g is None:
        g = goal_ep[:2]; src = "episode goal (rest of path %.1f m)" % L
    st = sc["robots"][0]["start"]
    sc["robots"][0]["goal"] = [round(g[0], 3), round(g[1], 3), 0.0]
    out = {"_comment": "T045 draft (%s: %s). Snapshot of %s session episode %d at %.2f s after reset = contact t %.2f s - 5 s "
                       "(contact ped %s, min %s m), il_snapshot bag mode, peds 1 s back along their velocity. Goal = %s. "
                       "Source session %s, scenario %s." % (typ, TYPES[typ], run, se, at, t, man[cid]["ped_id"], man[cid]["min_m"], src,
                                                            os.path.basename(sess), meta.get("source_scenario_name"))}
    out.update(sc)
    p = os.path.join(OUT, name + ".json")
    assert not os.path.exists(p), p
    json.dump(out, open(p, "w"), indent=2)
    os.rename(snap[:-5] + ".meta.json", os.path.join(OUT, name + ".meta.json"))
    summary.append((name, typ, cid, round(at, 2), st, sc["robots"][0]["goal"], round(math.hypot(g[0] - st[0], g[1] - st[1]), 1), src,
                    len(sc["obstacles"]["dynamic"])))
    print(*summary[-1], flush=True)
json.dump(summary, open(os.path.join(OUT, "_summary.json"), "w"), indent=1)
