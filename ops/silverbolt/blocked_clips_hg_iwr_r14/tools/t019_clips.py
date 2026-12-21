#!/usr/bin/env python3
"""T019 (silverbolt): frames and clips of the blocked-weave moments (moments_all.csv from t019_blocked.py).

  t019_clips.py frames DIR            -> DIR/frames/m<rank>_<suite>_ep<E>_{start,mid,end}.jpg for every passing moment
  t019_clips.py clips DIR RANK[,RANK] -> DIR/clips/clip<k>_<stage>_t<t0>.mp4 for the given ranks (1-based, passing order)
Video time = sim->wall interpolation of the episode events (wall_* columns) minus video_start_wall.txt of that run's
screen.mkv (the raw RViz recording, real wall-clock speed). Clip: from 2 s of sim time before the blockage starts to
about 2.5 s of sim after it ends, padded or trimmed to 8-15 s of video, 720 px wide, CRF raised until < 4 MB.
Label: stage + sim time span (top left) and a yellow "straight path blocked" tag while blocked >= 2.
"""
import csv
import os
import subprocess
import sys

MODE, D = sys.argv[1], sys.argv[2]
VID = {"il_kept_v2": "/root/il_data/hg_iwr_r14_explore/il_kept_v2/video",
       "il_dgap_fail_v2": "/root/il_data/hg_iwr_r14_explore/il_dgap_fail_v2/video",
       "il_snapshots_v2": "/root/il_data/hg_iwr_r14_explore/il_snapshots_v2/video",
       "il_crowd_v1": "/root/il_data/iwr_crowd_v1/video", "il_crowd_v2": "/root/il_data/iwr_crowd_v2/video"}
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
M = [r for r in csv.DictReader(open(os.path.join(D, "moments_all.csv"))) if r["passes"] == "True"]


def vstart(s):
    return float(open(os.path.join(VID[s], "video_start_wall.txt")).read())


def vt(r, key):
    return float(r[key]) - vstart(r["suite"])


if MODE == "frames":
    os.makedirs(os.path.join(D, "frames"), exist_ok=True)
    for k, r in enumerate(M, 1):
        a, b = vt(r, "wall_start"), vt(r, "wall_end")
        for name, t in (("start", a), ("mid", (a + b) / 2), ("end", b)):
            out = os.path.join(D, "frames", "m%02d_%s_ep%s_%s.jpg" % (k, r["suite"], r["episode"], name))
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "%.2f" % t, "-i", os.path.join(VID[r["suite"]], "screen.mkv"),
                            "-frames:v", "1", "-vf", "scale=960:-2", "-q:v", "3", out], check=True)
        print(k, r["suite"], r["episode"], r["stage"], r["t_start"], r["t_end"], "video %.1f-%.1f" % (a, b))
    sys.exit(0)

os.makedirs(os.path.join(D, "clips"), exist_ok=True)
rows = []
for n, k in enumerate([int(x) for x in sys.argv[3].split(",")], 1):
    r = M[k - 1]
    v_pre, v0, v1 = vt(r, "wall_pre2"), vt(r, "wall_start"), vt(r, "wall_end")
    rate = (v1 - v0) / max(float(r["t_end"]) - float(r["t_start"]), 0.1)  # video s per sim s
    t0 = float(r["t_start"])
    # blockage within 2 s of the episode start: start the clip at the episode start (reset) instead
    start = max(0.0, v_pre if t0 >= 2.0 else v0 - t0 * rate)
    length = min(15.0, max(8.0, (v1 - start) + 2.5 * rate))
    stage = r["stage"]
    dst = os.path.join(D, "clips", "clip%d_%s_t%s.mp4" % (n, stage, r["t_start"]))
    lab = "hg_iwr_r14  %s  (%s ep %s)  t %s-%s s sim" % (stage, r["suite"], r["episode"], r["t_start"], r["t_end"])
    tag = "straight path to goal blocked - up to %s peds" % r["max_blocked"]
    vf = ("scale=720:-2,drawtext=fontfile=%s:text='%s':fontsize=15:fontcolor=white:box=1:boxcolor=black@0.6:boxborderw=4:x=8:y=8,"
          "drawtext=fontfile=%s:text='%s':fontsize=16:fontcolor=black:box=1:boxcolor=yellow@0.85:boxborderw=4:x=8:y=34:"
          "enable='between(t\\,%.2f\\,%.2f)'") % (FONT, lab, FONT, tag, v0 - start, v1 - start)
    for crf in (24, 27, 30, 33):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "%.2f" % start, "-i", os.path.join(VID[r["suite"]], "screen.mkv"),
                        "-t", "%.2f" % length, "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf),
                        "-pix_fmt", "yuv420p", "-an", dst], check=True)
        if os.path.getsize(dst) < 4e6:
            break
    rows.append(dict(clip=os.path.basename(dst), rank=k, suite=r["suite"], episode=r["episode"], stage=stage,
                     video_from_s=round(start, 1), length_s=round(length, 1), video_s_per_sim_s=round(rate, 2), crf=crf,
                     size_mb=round(os.path.getsize(dst) / 1e6, 2)))
    print(rows[-1])
with open(os.path.join(D, "clips", "clips_index.csv"), "w") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
