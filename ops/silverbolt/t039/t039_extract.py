#!/usr/bin/env python3
"""T039: pedestrian speed per sim second and per wall second vs RTF, from existing recordings.

Runs inside il_aditya (needs rosbag). Read-only on all inputs.
  python3 t039_extract.py <sources.json> <out.csv>

Per episode (window = reset_k .. begin_{k+1} from episodes.csv, i.e. sim time the episode really ran):
  rtf        = (sim_{begin k+1} - sim_{reset k}) / (wall_{begin k+1} - wall_{reset k})
  ped speed  = |p(t+dt) - p(t)| / dt over ~0.5 s sim intervals per ped, from reset+2 s to the next begin;
               an interval counts as moving if > 0.05 m per sim s; jumps > 3 m/s are dropped.
  per wall s = the same intervals with dt_wall = dt_sim / rtf (episode-mean RTF; the bags carry sim time only).
  twist      = |agent twist| that pedsim publishes for the same moving samples (its own velocity estimate).
  vmax_agent = median AgentState.forces.vmax (pedsim's per-agent max speed).
Summer CSV (T035 session, no wall clock): sim speed for every episode; RTF only where T035 measured it from the
video's Task Reset lines (episodes 4-5, 0.4266).
"""
import ast
import csv
import glob
import json
import math
import os
import re
import sys

import numpy as np

TOPIC = "/pedsim_simulator/pedsim_agents_data"
SKIP_S, STEP_S, MOVING, JUMP = 2.0, 0.5, 0.05, 3.0
csv.field_size_limit(10 ** 9)


def vmax_from_diff(sess):
    """Pedsim.VMAX in effect: '+ VMAX = lp("VMAX", x)' in the recorded arena-rosnav diff, else the 0.5 default."""
    p = os.path.join(sess, "versions", "arena-rosnav.diff")
    if not os.path.exists(p):
        return ""
    txt = open(p, errors="replace").read()
    m = re.search(r'^\+\s*VMAX\s*=\s*lp\("VMAX",\s*([0-9.]+)\)', txt, re.M)
    if m:
        return float(m.group(1))
    m = re.search(r'^[ -]\s*VMAX\s*=\s*lp\("VMAX",\s*([0-9.]+)\)', txt, re.M)
    return float(m.group(1)) if m else ""


def episode_windows(sess):
    rows = list(csv.DictReader(open(os.path.join(sess, "episodes.csv"))))
    resets = {int(r["episode"]): r for r in rows if r["event"] == "reset"}
    begins = {int(r["episode"]): r for r in rows if r["event"] == "begin"}
    out = []
    for k in sorted(resets):
        r, n = resets[k], begins.get(k + 1)
        if n is None:
            continue  # last episode: no end marker with wall time
        s0, s1 = float(r["sim_time"]), float(n["sim_time"])
        w0, w1 = float(r["wall_time"]), float(n["wall_time"])
        if s1 - s0 < SKIP_S + 3 or w1 <= w0:
            continue
        out.append(dict(episode=k, stage=r["stage"], s0=s0, s1=s1, w0=w0, w1=w1, rtf=(s1 - s0) / (w1 - w0)))
    return out


def sample(eps, n):
    if n <= 0 or len(eps) <= n:
        return eps
    idx = np.unique(np.linspace(0, len(eps) - 1, n).round().astype(int))
    return [eps[i] for i in idx]


def speeds_from_tracks(tracks):
    """tracks: {id: [(t, x, y, twist_speed or nan), ...]} sorted by t -> arrays of interval speeds (sim) and twist."""
    sp, tw, n_all = [], [], 0
    for pts in tracks.values():
        last = None
        for t, x, y, v in pts:
            if last is None:
                last = (t, x, y)
                continue
            dt = t - last[0]
            if dt < STEP_S - 1e-6:
                continue
            s = math.hypot(x - last[1], y - last[2]) / dt
            last = (t, x, y)
            if s > JUMP:
                continue
            n_all += 1
            if s > MOVING:
                sp.append(s)
                if not math.isnan(v):
                    tw.append(v)
    return np.array(sp), np.array(tw), n_all


def bag_episode(bags, ep):
    import rosbag
    import rospy
    t0, t1 = ep["s0"] + SKIP_S, ep["s1"] - 0.1
    tracks, vmaxes = {}, []
    for b in bags:
        with rosbag.Bag(b) as bag:
            if bag.get_end_time() < t0 or bag.get_start_time() > t1:
                continue
            for _, msg, t in bag.read_messages(topics=[TOPIC], start_time=rospy.Time.from_sec(t0),
                                               end_time=rospy.Time.from_sec(t1)):
                ts = msg.header.stamp.to_sec() or t.to_sec()
                for a in msg.agent_states:
                    p = a.pose.position
                    tracks.setdefault(a.id, []).append(
                        (ts, p.x, p.y, math.hypot(a.twist.linear.x, a.twist.linear.y)))
                    if len(vmaxes) < 20000:
                        vmaxes.append(a.forces.vmax)
    for v in tracks.values():
        v.sort()
    return tracks, (float(np.median(vmaxes)) if vmaxes else float("nan"))


def summer(src):
    """T035 summer session CSV (sunstreaker, June 2026 arena). Time column: secs + padded nsecs read as float."""
    def dec_t(v):
        x = float(v) / 1e10
        s = math.floor(x)
        return s + (x - s) * 10.0
    folder = src["path"]
    ep = list(csv.reader(open(os.path.join(folder, "episode.csv"))))[1:]
    pd = list(csv.reader(open(os.path.join(folder, "pedsim_agents_data.csv"))))[1:]
    by_ep = {}
    for i in range(len(ep)):
        by_ep.setdefault(int(ep[i][1]), []).append((dec_t(ep[i][0]), pd[i][1]))
    rtf_known = {int(k): v for k, v in src.get("rtf_known", {}).items()}
    rows = []
    for k in sorted(by_ep):
        samples = sorted(by_ep[k])
        if len(samples) < 10:
            continue
        s0, s1 = samples[0][0], samples[-1][0]
        tracks = {}
        for t, raw in samples:
            if t < s0 + SKIP_S:
                continue
            for a in ast.literal_eval(raw):
                tracks.setdefault(a["id"], []).append((t, a["position"][0], a["position"][1], float("nan")))
        sp, tw, n_all = speeds_from_tracks(tracks)
        rtf = rtf_known.get(k, float("nan"))
        rows.append(row(src, "summer_csv", k, "gru_learn_scenario_2", s0, s1, rtf, sp, tw, n_all, float("nan"),
                        "RTF from T035 video resets" if k in rtf_known else "no wall clock"))
    return rows


def row(src, sess, k, stage, s0, s1, rtf, sp, tw, n_all, vmax_agent, note=""):
    med = float(np.median(sp)) if len(sp) else float("nan")
    return dict(
        source=src["name"], pc=src["pc"], vmax_setting=src.get("vmax", ""), vmax_agent_median=round(vmax_agent, 3),
        session=os.path.basename(sess.rstrip("/")), episode=k, stage=stage,
        sim_dur_s=round(s1 - s0, 2), wall_dur_s=round((s1 - s0) / rtf, 2) if rtf == rtf else "",
        rtf=round(rtf, 4) if rtf == rtf else "",
        n_intervals=n_all, frac_moving=round(len(sp) / n_all, 3) if n_all else "",
        ped_speed_sim_median=round(med, 4), ped_speed_sim_mean=round(float(np.mean(sp)), 4) if len(sp) else "",
        ped_speed_sim_p90=round(float(np.percentile(sp, 90)), 4) if len(sp) else "",
        ped_speed_wall_median=round(med * rtf, 4) if rtf == rtf else "",
        twist_speed_median=round(float(np.median(tw)), 4) if len(tw) else "",
        note=note)


def main():
    sources, out = json.load(open(sys.argv[1])), sys.argv[2]
    only = set(sys.argv[3:])
    rows = []
    for src in sources:
        if only and src["name"] not in only:
            continue
        if src.get("kind") == "summer_csv":
            rows += summer(src)
            print(src["name"], "summer", len(rows), flush=True)
            continue
        sessions = []
        for g in src["globs"]:
            sessions += sorted(d for d in glob.glob(g) if glob.glob(os.path.join(d, "session_*.bag")))
        per = src.get("per_session", 10)
        for sess in sessions:
            eps = episode_windows(sess)
            if not eps:
                continue
            vset = src.get("vmax", "") or vmax_from_diff(sess)
            diffv = vmax_from_diff(sess)
            bags = sorted(glob.glob(os.path.join(sess, "session_*.bag")))
            for ep in sample(eps, per):
                tracks, vmax_agent = bag_episode(bags, ep)
                sp, tw, n_all = speeds_from_tracks(tracks)
                note = "" if diffv in ("", vset) else "diff says VMAX %s" % diffv
                r = row(dict(src, vmax=vset), sess, ep["episode"], ep["stage"], ep["s0"], ep["s1"], ep["rtf"],
                        sp, tw, n_all, vmax_agent, note)
                rows.append(r)
                print(src["name"], r["session"][:40], ep["episode"], "rtf", r["rtf"], "sim", r["ped_speed_sim_median"],
                      "wall", r["ped_speed_wall_median"], "vmax_agent", r["vmax_agent_median"], flush=True)
    keys = list(rows[0].keys())
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, keys)
        w.writeheader()
        w.writerows(rows)
    print("wrote", out, len(rows))


if __name__ == "__main__":
    main()
