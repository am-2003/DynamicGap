# T045 (jazz): pull the state around every contact that has a session bag.
# For each contact: robot odom and all pedsim agents from contact-6 s to contact+1.5 s, the global plans
# (NavfnROS) and executed DynamicGap trajectories (curr_exec_dg_traj) in that window, and the
# /rto/manual_gap_sample selected gap identities if the session recorded them (T044 shadow runs).
# usage (container): python3 extract_contacts_t045.py manifest_t045.csv out.pkl
import sys, csv, math, pickle, collections
sys.path.insert(0, "/root/arena_ws/src/planners/dynamic_gap/il_tools")
import il_bags, rosbag, rospy

man, outp = sys.argv[1], sys.argv[2]
rows = [r for r in csv.DictReader(open(man)) if r["session"] != "no bag"]
by_sess = collections.defaultdict(list)
for r in rows:
    by_sess[r["session"]].append(r)

def yaw(q):
    return math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y * q.y + q.z * q.z))

TOP = ["/rto/odom", "/pedsim_simulator/pedsim_agents_data", "/rto/move_base_flex/NavfnROS/plan",
       "/rto/curr_exec_dg_traj", "/rto/manual_gap_sample"]
out = {}
for sess, rs in by_sess.items():
    ev = il_bags.load_episode_events(sess)
    resets = {int(e["episode"]): e for e in ev if e["event"] == "reset"}
    bags = il_bags.bag_files(sess)
    print(sess, len(rs), "contacts", bags, flush=True)
    for r in rs:
        e = resets[int(r["session_episode"])]
        T_reset = float(e["sim_time"]); T0 = T_reset + float(r["t"])
        w0, w1 = T0 - 6.0, T0 + 1.5
        D = dict(row=r, reset=T_reset, T0=T0, start=e["start"], goal=e["goal"],
                 scenario_file=e.get("scenario_file", ""), odom=[], peds=[], plans=[], trajs=[], samples=[])
        for bf in bags:
            b = rosbag.Bag(bf)
            for topic, m, t in b.read_messages(topics=TOP, start_time=rospy.Time.from_sec(max(0.0, w0)),
                                               end_time=rospy.Time.from_sec(w1)):
                ts = t.to_sec()
                if topic == "/rto/odom":
                    p = m.pose.pose; v = m.twist.twist
                    D["odom"].append((ts, p.position.x, p.position.y, yaw(p.orientation), v.linear.x, v.linear.y, v.angular.z))
                elif topic.startswith("/pedsim"):
                    D["peds"].append((ts, [(a.id, a.pose.position.x, a.pose.position.y, a.twist.linear.x, a.twist.linear.y)
                                           for a in m.agent_states]))
                elif topic.endswith("/plan"):
                    D["plans"].append((ts, m.header.frame_id, [(q.pose.position.x, q.pose.position.y) for q in m.poses]))
                elif topic.endswith("curr_exec_dg_traj"):
                    for mk in m.markers:
                        if mk.ns == "currentTraj" and mk.points:
                            D["trajs"].append((ts, mk.header.frame_id, [(q.x, q.y) for q in mk.points]))
                else:
                    D["samples"].append((ts, getattr(m, "selected_idx", None), getattr(m, "selected_left_model_id", None),
                                         getattr(m, "selected_right_model_id", None), getattr(m, "source", None)))
            b.close()
        out[r["cid"]] = D
        print("  ", r["cid"], len(D["odom"]), len(D["peds"]), len(D["plans"]), len(D["trajs"]), len(D["samples"]), flush=True)
pickle.dump(out, open(outp, "wb"), protocol=4)
print("wrote", outp, len(out))
