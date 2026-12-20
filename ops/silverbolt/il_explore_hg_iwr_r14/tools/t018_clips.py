#!/usr/bin/env python3
"""T018 (silverbolt): pick up to 6 best "IL shines" moments over all suites and cut clips (<= 15 s, 720 px, < 5 MB).

Candidates: dense_crowd_pass moments (>= 5 peds within 2.5 m, speed > 0.2 m/s, no contact, >= 2 s).
Only passes whose closest ped stays >= 0.6 m (clear of the 0.55 m contact line).
Rank: peds_nearby_mean * length_s, x1.5 if the whole episode was a collision-free goal. At most one clip per
episode and two per suite, so the clips cover different scenes. Clip = moment start - 2 s (video time),
length min(15, moment video length + 4) s, cut from the labelled suite mp4 (labels and banner included).
Writes /root/il_data/hg_iwr_r14_explore/clips/clipN_<suite>_ep<E>.mp4 and clips.csv.
"""
import csv
import os
import subprocess

B = "/root/il_data/hg_iwr_r14_explore"
SUITES = {"il_kept_v2": "il_kept_v2", "il_dgap_fail_v2": "il_dgap_fail_v2", "il_snapshots_v2": "il_snapshots_v2",
          "il_crowd_v1": "il_crowd_v1_rescore"}
SHARE = "/root/share/hg_iwr_r14_explore"
OUT = os.path.join(B, "clips")
MIN_CLEAR = 0.6  # m: clips only of passes with a clear margin to the 0.55 m contact distance
os.makedirs(OUT, exist_ok=True)

ms = []
for suite, d in SUITES.items():
    p = os.path.join(B, d, "moments_t018.csv")
    if not os.path.exists(p):
        continue
    rows = list(csv.DictReader(open(p)))
    cf_eps = {r["episode"] for r in rows if r["kind"] == "cf_goal_dense"}
    for r in rows:
        if r["kind"] != "dense_crowd_pass" or r["video_t_start_s"] == "":
            continue
        if float(r["closest_ped_m"]) < MIN_CLEAR:  # skip passes that graze the 0.55 m contact line
            continue
        r["score"] = float(r["peds_nearby_mean"]) * float(r["length_s"]) * (1.5 if r["episode"] in cf_eps else 1.0)
        r["episode_cf"] = r["episode"] in cf_eps
        ms.append(r)
ms.sort(key=lambda r: -r["score"])
picked, per_suite, eps = [], {}, set()
for r in ms:
    if len(picked) == 6:
        break
    if (r["suite"], r["episode"]) in eps or per_suite.get(r["suite"], 0) >= 2:
        continue
    picked.append(r); eps.add((r["suite"], r["episode"])); per_suite[r["suite"]] = per_suite.get(r["suite"], 0) + 1

out_rows = []
for i, r in enumerate(picked, 1):
    src = os.path.join(SHARE, "hg_iwr_r14_%s.mp4" % r["suite"])
    v0, v1 = float(r["video_t_start_s"]), float(r["video_t_end_s"])
    start = max(0.0, v0 - 2.0)
    length = min(15.0, (v1 - v0) + 4.0)
    dst = os.path.join(OUT, "clip%d_%s_ep%s.mp4" % (i, r["suite"], r["episode"]))
    for crf in (26, 29, 32, 35):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "%.2f" % start, "-i", src, "-t", "%.2f" % length,
                        "-vf", "scale=720:-2", "-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf),
                        "-pix_fmt", "yuv420p", "-an", dst], check=True)
        if os.path.getsize(dst) < 5e6:
            break
    out_rows.append(dict(clip=os.path.basename(dst), suite=r["suite"], episode=r["episode"], stage=r["stage"],
                         stage_type=r["stage_type"], t_start_s=r["t_start_s"], t_end_s=r["t_end_s"],
                         peds_nearby_max=r["peds_nearby_max"], peds_nearby_mean=r["peds_nearby_mean"],
                         robot_speed_mean_mps=r["robot_speed_mean_mps"], closest_ped_m=r["closest_ped_m"],
                         episode_cf=r["episode_cf"], video=os.path.basename(src), video_t_start_s=r["video_t_start_s"],
                         clip_from_video_s=round(start, 1), clip_len_s=round(length, 1), crf=crf,
                         size_mb=round(os.path.getsize(dst) / 1e6, 2), description=r["description"]))
    print(out_rows[-1])
with open(os.path.join(OUT, "clips.csv"), "w") as f:
    w = csv.DictWriter(f, fieldnames=list(out_rows[0])); w.writeheader(); w.writerows(out_rows)
