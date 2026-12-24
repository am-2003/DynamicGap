"""T035: build the 4 canonical 30 s scenarios from the summer run (sunstreaker dgap_26-06-06_ped_50_3).

Uses il_snapshot_lib (copied unchanged from the container's dynamic_gap il_tools) for the JSON: robot start = odom
pose at t0 (interpolated), goal = the episode's start_goal.csv goal, peds = position at t0 put lead_s = 1 s back
along their velocity (as il_snapshot does), remaining waypoints from the source scenario (the one the ped's
recorded destination points to first), static obstacles from the source scenario. waypoint_mode is then set to 0.

usage: python3 -I t035_build.py SAMPLES.pkl LIB_DIR SRC_DIR OUT_DIR
"""
import hashlib
import json
import math
import os
import pickle
import sys

S = pickle.load(open(sys.argv[1], "rb"))
sys.path.insert(0, sys.argv[2])
import il_snapshot_lib as lib  # noqa: E402

SRC_DIR, OUT = sys.argv[3], sys.argv[4]
RUN = "dgap_26-06-06_ped_50_3"
ANCHOR_SIM, ANCHOR_WALL, ANCHOR_VIDEO = 143.865, 1780775126.75, 25 * 60 + 6
RTF = 0.4266  # (143.865-99.85)/(1780775126.75-1780775023.58), from the three Task Reset lines read off the video

MOMENTS = [
    dict(stem="canon_summer_2500_trapped", video="25:00", ep=6, t0=143.865 + 0.5, window=(144.4, 159.0),
         what="robot starts inside a crowd right after the 143.865 s reset; 0-15 s: path 12 m but net progress "
              "toward the goal only 3.9 m (14.3 -> 10.4 m), 3-4 peds within 1.5 m from 8.4 s on"),
    dict(stem="canon_summer_2658_dense", video="26:58", ep=7, t0=191.8, window=(196.8, 201.0),
         what="densest moment of episodes 6-9: 10-12 peds within 3 m, 2-4 within 1.5 m, robot at 0.4-0.6 m/s "
              "zig-zagging at (18.5-19.2, 10.1-11.3)"),
    dict(stem="canon_summer_2858_boxed_in", video="28:58", ep=9, t0=241.8, window=(246.8, 249.8),
         what="robot drives NE into the middle (15-16, 13.8); peds close in from the front (2-3) and from behind "
              "(1-3) at once, robot stops 248.0-249.4 s (0.03 m/s) with 5 peds within 1.5 m, then backs out W"),
    dict(stem="canon_summer_3533_dead_end", video="35:33", ep=15, t0=408.8, window=(413.4, 416.8),
         what="no static obstacles in v4 and the robot is >5 m from every wall, so the dead end is a pocket of "
              "peds: robot drives NE into (15.0, 13.5) with 3 closing peds ahead (11 within 3 m), reverses at "
              "414.8 s, again at 416.0 s (5 within 1.5 m), then escapes N-E"),
]


def ep_samples(e):
    return [s for s in S if s["ep"] == e and s["peds"]]


def interp(ss, t):
    """Robot (x, y) and {pid: (x, y, dest, type)} at time t (linear between the bracketing samples)."""
    for a, b in zip(ss, ss[1:]):
        if a["t"] <= t <= b["t"]:
            break
    else:
        a = b = ss[0] if t < ss[0]["t"] else ss[-1]
    w = 0.0 if b["t"] == a["t"] else (t - a["t"]) / (b["t"] - a["t"])
    rx, ry = a["x"] + w * (b["x"] - a["x"]), a["y"] + w * (b["y"] - a["y"])
    peds = {}
    for k, p in a["peds"].items():
        q = b["peds"].get(k, p)
        peds[k] = (p["position"][0] + w * (q["position"][0] - p["position"][0]),
                   p["position"][1] + w * (q["position"][1] - p["position"][1]),
                   (q if w > 0.5 else p)["destination"])
    return (rx, ry), peds


def md5(path):
    return hashlib.md5(open(path, "rb").read()).hexdigest()


def video_of(t):
    v = ANCHOR_VIDEO + (t - ANCHOR_SIM) / RTF
    return "%d:%04.1f" % (v // 60, v % 60)


os.makedirs(OUT, exist_ok=True)
src_path = os.path.join(SRC_DIR, "0_50ped_middle_start_v4.json")
src = json.load(open(src_path))
# sunstreaker's v4 differs from this container's for a few waypoints (agent33/47/48 first waypoint 0.7-0.9 m off):
# replace each container waypoint by the recorded pedsim destination (episodes 6-15) that is nearest to it
recorded = {}
for s in S:
    if 6 <= s["ep"] <= 15:
        for k, p in s["peds"].items():
            recorded.setdefault(k, set()).add(tuple(round(v, 3) for v in p["destination"]))
fixed = {}
for a in src["obstacles"]["dynamic"]:
    for i, w in enumerate(a["waypoints"]):
        dmin, best = min((math.hypot(w[0] - r[0], w[1] - r[1]), r) for r in recorded.get(a["name"], {(w[0], w[1])}))
        if 0.05 < dmin < 1.5:
            fixed.setdefault(a["name"], []).append({"index": i, "container": w[:2], "summer": list(best)})
            a["waypoints"][i] = [best[0], best[1], 0.0]
            if i == 0 and math.hypot(a["pos"][0] - w[0], a["pos"][1] - w[1]) < 1e-6:
                a["pos"] = [best[0], best[1], 0.0]
print("waypoints replaced from the recording:", json.dumps(fixed))
for m in MOMENTS:
    ss = ep_samples(m["ep"])
    t0 = m["t0"]
    assert ss[0]["t"] - 0.6 <= t0 <= ss[-1]["t"], (m["stem"], ss[0]["t"], t0)
    (rx, ry), peds = interp(ss, t0)
    ta, tb = max(t0 - 0.4, ss[0]["t"]), t0 + 0.4
    if tb - ta < 0.6:
        tb = ta + 0.8
    (ax, ay), pa = interp(ss, ta)
    (bx, by), pb = interp(ss, tb)
    dt = tb - ta
    if math.hypot(bx - ax, by - ay) > 0.15:
        yaw = math.atan2(by - ay, bx - ax)
    else:
        g = ss[0]["goal"]
        yaw = math.atan2(g[1] - ry, g[0] - rx)
    agents = []
    for k, (x, y, dest) in peds.items():
        vx = (pb[k][0] - pa[k][0]) / dt
        vy = (pb[k][1] - pa[k][1]) / dt
        agents.append({"id": k, "x": x, "y": y, "vx": vx, "vy": vy, "dest": tuple(dest)})
    agents.sort(key=lambda a: int(a["id"][5:]))
    goal = tuple(ss[0]["goal"])
    sc = lib.build_scenario((rx, ry, yaw), goal, agents, source=src, lead_s=1.0)
    for d in sc["obstacles"]["dynamic"]:
        d["waypoint_mode"] = 0
    folder = "gru_learn_scenario_%d" % (m["ep"] // 5 + 2)
    meta = {
        "task": "T035 silverbolt", "moment": m["stem"], "what": m["what"],
        "source_run": RUN + " (sunstreaker, Abdel ~/MGS_arena_has_issues, 2026-06-06), OneDrive "
                      "gtonedrive:summer_dg_video_session/" + RUN,
        "stage_folder": "dgap/" + folder + " (recorder folder in which the episode starts; data.csv labels every "
                        "episode 'gru_learn_scenario_2')",
        "source_scenario": "0_50ped_middle_start_v4.json (episodes 6-15 of the run; ped spawn positions match "
                           "within 0.09-0.15 m)",
        "source_scenario_md5": md5(src_path),
        "source_waypoints_replaced_from_recording": fixed,
        "episode": m["ep"],
        "episode_start_sim_s": ss[0]["t"],
        "sim_time_t0_s": round(t0, 3),
        "behaviour_window_sim_s": list(m["window"]),
        "wall_time_t0_est": round(ANCHOR_WALL + (t0 - ANCHOR_SIM) / RTF, 2),
        "video_time_t0_est": video_of(t0),
        "video_time_behaviour_est": video_of(m["window"][0]) + "-" + video_of(m["window"][1]),
        "video_moment_named": m["video"],
        "time_mapping": "wall = 1780775126.75 + (sim - 143.865)/%.4f; video = 25:06 + same offset "
                        "(single sim clock over the whole run, RTF from the 99.85/119.84/143.865 s resets)" % RTF,
        "robot_t0": [round(rx, 3), round(ry, 3), round(yaw, 3)],
        "goal": list(goal),
        "lead_s": 1.0, "robot_lead_s": 0.0, "waypoint_mode": 0,
        "ped_speed_note": "summer peds walked at median 0.51 m/s (max 0.64); here VMAX 0.25 -> cruise ~0.225 m/s",
        "ped_speeds_at_t0": {a["id"]: round(math.hypot(a["vx"], a["vy"]), 3) for a in agents},
        "n_peds": len(agents),
        "global_planner_note": "the summer run had dynamic agents in the global planner; the reproduction uses "
                               "the static-map-only global costmap (md5 1a4b11d6...)",
    }
    p = lib.write_snapshot(OUT, sc, meta, stem=m["stem"])
    d = [math.hypot(a["x"] - rx, a["y"] - ry) for a in agents]
    print(p, "robot (%.2f,%.2f,%.2f)" % (rx, ry, yaw), "peds within 1.5/3 m at t0: %d/%d" %
          (sum(x < 1.5 for x in d), sum(x < 3 for x in d)), "video t0", video_of(t0))
