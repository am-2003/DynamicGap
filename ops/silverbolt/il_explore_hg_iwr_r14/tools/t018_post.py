#!/usr/bin/env python3
"""T018 (silverbolt) post-processing for one suite: moments, summary, labelled video, clip candidates.

  t018_post.py SUITE SESSION_DIR SCORE_DIR VIDEO_DIR [--max-episode N] [--no-video]
Reads SCORE_DIR/metrics_t018{,_contacts,_ts}.csv (t018_score.py) and SESSION_DIR/episodes.csv,
VIDEO_DIR/{screen.mkv, video_start_wall.txt}. Writes SCORE_DIR/{moments_t018.csv, summary_t018.md, summary_t018.json}
and /root/share/hg_iwr_r14_explore/<SUITE>.mp4 (1280 px, CRF 26, labels per episode, moment banners).
Video timestamps in moments_t018.csv are seconds in that mp4 (same timeline as screen.mkv).

Moment (task T018):
  stretch: peds within 2.5 m >= 5 and robot speed > 0.2 m/s and closest ped > 0.55 m (no contact), held >= 2.0 sim s;
           dips of the crowd/speed condition up to 0.5 s are bridged, a contact (closest <= 0.55 m) always ends it.
  cf_goal_dense: collision-free goal on an episode whose max local crowd (peds within 2.5 m) >= 5.
"""
import csv
import json
import os
import statistics as stt
import subprocess
import sys

sys.path.insert(0, "/root/arena_ws/src/planners/dynamic_gap/il_tools")
import il_bags  # noqa: E402

SUITE, SESSION, SD, VID = sys.argv[1:5]
NO_VIDEO = "--no-video" in sys.argv
MAX_EP = int(sys.argv[sys.argv.index("--max-episode") + 1]) if "--max-episode" in sys.argv else None
SHARE = "/root/share/hg_iwr_r14_explore"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
N_DENSE, V_MOVE, D_CONTACT, MIN_LEN, BRIDGE = 5, 0.2, 0.55, 2.0, 0.5
TYPES = json.load(open("/root/il_data/tools/t018_stage_types.json"))

rows = [r for r in csv.DictReader(open(os.path.join(SD, "metrics_t018.csv")))
        if MAX_EP is None or int(r["episode"]) <= MAX_EP]
ts = {}
for r in csv.DictReader(open(os.path.join(SD, "metrics_t018_ts.csv"))):
    ts.setdefault(int(r["episode"]), []).append((float(r["t_in_episode_s"]), float(r["sim_time_s"]),
                                                 int(r["peds_within_2_5m"]), float(r["robot_speed_mps"]),
                                                 float(r["closest_ped_m"])))
events = il_bags.load_episode_events(SESSION)
anchors = sorted((float(e["sim_time"]), float(e["wall_time"])) for e in events if e.get("sim_time") and e.get("wall_time"))
spans = il_bags.episode_spans(events)
have_video = os.path.exists(os.path.join(VID, "screen.mkv")) and os.path.exists(os.path.join(VID, "video_start_wall.txt"))
vstart = float(open(os.path.join(VID, "video_start_wall.txt")).read()) if have_video else None


def stage_type(stage):
    if stage in TYPES:
        return TYPES[stage]["source"]
    p = stage.split("_")  # il_crowd_v1_050p_cross_0
    return "%s %s" % (p[3], p[4]) if stage.startswith("il_crowd") else stage


def sim_to_wall(t_sim):
    lo = max((a for a in anchors if a[0] <= t_sim), default=anchors[0])
    hi = min((a for a in anchors if a[0] > t_sim), default=None)
    if hi is None or hi[0] == lo[0]:
        prev = [a for a in anchors if a[0] < lo[0] - 1.0]
        slope = (lo[1] - prev[-1][1]) / (lo[0] - prev[-1][0]) if prev else 1.5
        return lo[1] + (t_sim - lo[0]) * slope
    return lo[1] + (t_sim - lo[0]) * (hi[1] - lo[1]) / (hi[0] - lo[0])


def vt(t_sim):
    return round(sim_to_wall(t_sim) - vstart, 1) if have_video else ""


# ------------------------------------------------------------------ moments
moments = []
for r in rows:
    e = int(r["episode"])
    S = ts.get(e, [])
    cur, bad_since = None, None
    stretches = []
    for t, tsim, n, v, c in S:
        good = n >= N_DENSE and v > V_MOVE and c > D_CONTACT
        if c <= D_CONTACT:  # contact ends a stretch
            if cur: stretches.append(cur)
            cur, bad_since = None, None
            continue
        if good:
            if cur is None:
                cur = [t, t, tsim, []]
            cur[1] = t
            cur[3].append((n, v, c))
            bad_since = None
        elif cur is not None:
            bad_since = bad_since if bad_since is not None else t
            if t - bad_since > BRIDGE:
                stretches.append(cur); cur, bad_since = None, None
    if cur: stretches.append(cur)
    for t0, t1, tsim0, smp in stretches:
        if t1 - t0 < MIN_LEN:
            continue
        ns = [s[0] for s in smp]; vs = [s[1] for s in smp]; cs = [s[2] for s in smp]
        moments.append(dict(suite=SUITE, episode=e, stage=r["stage"], stage_type=stage_type(r["stage"]),
                            kind="dense_crowd_pass", t_start_s=round(t0, 1), t_end_s=round(t1, 1),
                            length_s=round(t1 - t0, 1), peds_nearby_max=max(ns), peds_nearby_mean=round(stt.mean(ns), 1),
                            robot_speed_mean_mps=round(stt.mean(vs), 2), robot_speed_min_mps=round(min(vs), 2),
                            closest_ped_m=round(min(cs), 2), episode_result=r["result"], episode_contacts=int(r["contacts"]),
                            description="keeps moving at %.2f m/s (min %.2f) past up to %d peds within 2.5 m (mean %.1f), closest %.2f m, no contact" % (
                                stt.mean(vs), min(vs), max(ns), stt.mean(ns), min(cs)),
                            video_t_start_s=vt(tsim0), video_t_end_s=vt(tsim0 + (t1 - t0))))
    if r["cf_success"] == "True" and int(r["max_local_crowd"]) >= N_DENSE:
        a = spans[e][0]
        dense = [s for s in S if s[2] >= N_DENSE]
        vs = [s[3] for s in S]
        moments.append(dict(suite=SUITE, episode=e, stage=r["stage"], stage_type=stage_type(r["stage"]),
                            kind="cf_goal_dense", t_start_s=0.0, t_end_s=float(r["duration_s"]), length_s=float(r["duration_s"]),
                            peds_nearby_max=int(r["max_local_crowd"]),
                            peds_nearby_mean=round(stt.mean(s[2] for s in S), 1) if S else "",
                            robot_speed_mean_mps=round(stt.mean(vs), 2) if vs else "", robot_speed_min_mps=round(min(vs), 2) if vs else "",
                            closest_ped_m=float(r["min_ped_m"]), episode_result=r["result"], episode_contacts=0,
                            description="collision-free goal in %.1f s; up to %d peds within 2.5 m (%.1f s with >= 5), closest %.2f m" % (
                                float(r["duration_s"]), int(r["max_local_crowd"]),
                                (dense[-1][0] - dense[0][0]) if dense else 0, float(r["min_ped_m"])),
                            video_t_start_s=vt(a), video_t_end_s=vt(a + float(r["duration_s"]))))
moments.sort(key=lambda m: (m["episode"], m["t_start_s"]))
fields = ["suite", "episode", "stage", "stage_type", "kind", "t_start_s", "t_end_s", "length_s", "peds_nearby_max",
          "peds_nearby_mean", "robot_speed_mean_mps", "robot_speed_min_mps", "closest_ped_m", "episode_result",
          "episode_contacts", "description", "video_t_start_s", "video_t_end_s"]
with open(os.path.join(SD, "moments_t018.csv"), "w") as f:
    w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(moments)

# ------------------------------------------------------------------ summary


def fl(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def summarize(rs):
    n = len(rs)
    goals = [r for r in rs if r["result"] == "GOAL"]
    rt = [fl(r["rtf"]) for r in rs if fl(r["rtf"]) is not None]
    return dict(stages=n, goal=len(goals), cf=sum(r["cf_success"] == "True" for r in rs),
                cf_rate=round(sum(r["cf_success"] == "True" for r in rs) / n, 2) if n else None,
                contacts_sum=sum(int(r["contacts"]) for r in rs),
                contacts_mean=round(stt.mean(int(r["contacts"]) for r in rs), 2) if n else None,
                contact_s_mean=round(stt.mean(float(r["contact_s"]) for r in rs), 2) if n else None,
                ttg_mean=round(stt.mean(float(r["time_to_goal_s"]) for r in goals), 1) if goals else None,
                closest_median=round(stt.median(float(r["min_ped_m"]) for r in rs), 2) if n else None,
                crowd_mean=round(stt.mean(int(r["max_local_crowd"]) for r in rs), 1) if n else None,
                rtf_min=min(rt) if rt else None, rtf_max=max(rt) if rt else None,
                rtf_below_05=sum(x < 0.5 for x in rt))


summ = dict(suite=SUITE, all=summarize(rows), by_type={})
for ty in sorted({stage_type(r["stage"]) for r in rows}):
    summ["by_type"][ty] = summarize([r for r in rows if stage_type(r["stage"]) == ty])
summ["moments"] = dict(dense_crowd_pass=sum(m["kind"] == "dense_crowd_pass" for m in moments),
                       cf_goal_dense=sum(m["kind"] == "cf_goal_dense" for m in moments))
json.dump(summ, open(os.path.join(SD, "summary_t018.json"), "w"), indent=1)

L = ["## %s (hg_iwr_r14, 1 ep per stage)" % SUITE, "",
     "| # | stage | type | peds | outcome | time to goal s | contacts | contact s | closest m | coll-free | max local crowd | rtf |",
     "|---|---|---|---|---|---|---|---|---|---|---|---|"]
for r in rows:
    rtf = fl(r["rtf"])
    L.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
        r["episode"], r["stage"], stage_type(r["stage"]), r["peds_in_sim"], r["result"].lower(), r["time_to_goal_s"] or "-",
        r["contacts"], r["contact_s"], r["min_ped_m"], "yes" if r["cf_success"] == "True" else "no", r["max_local_crowd"],
        ("**%.2f**" % rtf if rtf < 0.5 else "%.2f" % rtf) if rtf is not None else "-"))
L += ["", "| group | stages | goal | collision-free | cf rate | contacts mean (sum) | contact s mean | time to goal mean s | closest median m | max local crowd mean | rtf min-max | rtf < 0.5 |",
      "|---|---|---|---|---|---|---|---|---|---|---|---|"]
for name, s in [("**all**", summ["all"])] + list(summ["by_type"].items()):
    L.append("| %s | %d | %d | %d | %s | %s (%d) | %s | %s | %s | %s | %s-%s | %d |" % (
        name, s["stages"], s["goal"], s["cf"], s["cf_rate"], s["contacts_mean"], s["contacts_sum"], s["contact_s_mean"],
        s["ttg_mean"] if s["ttg_mean"] is not None else "-", s["closest_median"], s["crowd_mean"], s["rtf_min"], s["rtf_max"],
        s["rtf_below_05"]))
L += ["", "moments: %d dense-crowd passes, %d collision-free goals with max local crowd >= 5" % (
    summ["moments"]["dense_crowd_pass"], summ["moments"]["cf_goal_dense"])]
open(os.path.join(SD, "summary_t018.md"), "w").write("\n".join(L) + "\n")
print("\n".join(L))

if NO_VIDEO or not have_video:
    sys.exit(0)

# ------------------------------------------------------------------ labelled video
mkv = os.path.join(VID, "screen.mkv")
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mkv]).decode())
esc = lambda s: s.replace("\\", "").replace(":", " ").replace("'", "").replace(",", " ").replace("%", "pct")
filt = ["scale=1280:-2"]
end_v = 0.0
for r in rows:
    e = int(r["episode"])
    a, b = spans[e]
    b = b if b is not None else a + float(r["duration_s"])
    va, vb = max(vt(a), 0.0), min(vt(b), dur)
    end_v = max(end_v, vb)
    txt = "ep %d  %s (%s)  %s peds - %s%s - %s contacts - closest %.2f m - max %s peds within 2.5 m" % (
        e, r["stage"], stage_type(r["stage"]), r["peds_in_sim"], r["result"],
        (" %.1f s" % float(r["time_to_goal_s"])) if r["time_to_goal_s"] else "", r["contacts"], float(r["min_ped_m"]),
        r["max_local_crowd"])
    filt.append("drawtext=fontfile=%s:text='%s':fontsize=17:fontcolor=white:box=1:boxcolor=black@0.65:boxborderw=6:"
                "x=10:y=h-th-14:enable='between(t\\,%.2f\\,%.2f)'" % (FONT, esc(txt), va, vb))
for m in moments:
    if m["kind"] != "dense_crowd_pass":
        continue
    txt = "IL moment - %d peds within 2.5 m - %.2f m/s - no contact" % (m["peds_nearby_max"], m["robot_speed_mean_mps"])
    filt.append("drawtext=fontfile=%s:text='%s':fontsize=22:fontcolor=black:box=1:boxcolor=yellow@0.85:boxborderw=6:"
                "x=w-tw-14:y=46:enable='between(t\\,%.2f\\,%.2f)'" % (FONT, esc(txt), m["video_t_start_s"], m["video_t_end_s"]))
filt.append("drawtext=fontfile=%s:text='HG-IWR r14 on %s (silverbolt T018 2026-12-19)':fontsize=20:fontcolor=white:"
            "box=1:boxcolor=black@0.5:boxborderw=5:x=10:y=8" % (FONT, SUITE))
os.makedirs(SHARE, exist_ok=True)
fs = os.path.join(SD, "label_filter_t018.txt")
open(fs, "w").write(",\n".join(filt))
mp4 = os.path.join(SHARE, "hg_iwr_r14_%s.mp4" % SUITE)
cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", mkv]
if MAX_EP is not None:
    cmd += ["-t", "%.2f" % min(dur, end_v + 2.0)]
cmd += ["-filter_script:v", fs, "-c:v", "libx264", "-threads", "8", "-preset", "veryfast", "-crf", "26",
        "-pix_fmt", "yuv420p", "-an", mp4]
subprocess.run(cmd, check=True)
print("wrote", mp4, "%.1f MB" % (os.path.getsize(mp4) / 1e6))
