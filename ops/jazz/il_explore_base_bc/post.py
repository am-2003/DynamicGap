# T022 (jazz): after run_all.sh. For each suite: labelled H.264 video (1280 wide, CRF 26) from video/screen.mkv,
# summary row; then up to 6 clips of the best dense-crowd moments (720 wide, <= 15 s, played at sim real time).
# usage (in the container): python3 post.py <ops_out_dir_in_container> <share_out_dir>
import csv, subprocess, os, sys, json
R = "/root/il_data/base_bc_explore/"; OPS = sys.argv[1]; SH = sys.argv[2]
SUITES = ["il_crowd_v1", "il_crowd_v2", "il_kept_v2", "il_dgap_fail_v2"]
F = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
os.makedirs(OPS + "/clips", exist_ok=True); os.makedirs(SH, exist_ok=True)
def dur_of(p): return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).decode())
summary, allmom = [], []
for s in SUITES:
    D = R + s + "/"; V = D + "video/"
    if not os.path.exists(D + "metrics.csv"): print(s, "no metrics"); continue
    rows = list(csv.DictReader(open(D + "metrics.csv")))
    mom = list(csv.DictReader(open(D + "metrics_moments.csv")))
    for n in ["metrics.csv", "metrics_contacts.csv", "metrics_moments.csv"]:
        subprocess.check_call(["cp", D + n, OPS + "/" + s + "_" + n.replace("metrics_", "").replace("metrics", "metrics")])
    n = len(rows); cf = sum(r["cf_success"] == "True" for r in rows); g = sum(r["result"] == "GOAL" for r in rows)
    tg = [float(r["duration_s"]) for r in rows if r["result"] == "GOAL"]
    rt = [float(r["rtf"]) for r in rows if r["rtf"]]
    summary.append(dict(suite=s, stages=n, goals=g, collision_free=cf, cf_rate=round(cf / n, 2),
        mean_contacts=round(sum(int(r["contacts"]) for r in rows) / n, 2), mean_contact_s=round(sum(float(r["contact_s"]) for r in rows) / n, 2),
        mean_time_to_goal_s=round(sum(tg) / len(tg), 1) if tg else "", mean_max_local_crowd=round(sum(int(r["max_local_crowd"]) for r in rows) / n, 1),
        dense_pass_moments=sum(m["kind"] == "dense_pass" for m in mom), cf_goal_dense=sum(m["kind"] == "cf_goal_dense" for m in mom),
        rtf_min=min(rt) if rt else "", rtf_max=max(rt) if rt else "", stages_rtf_below_0_5=sum(x < 0.5 for x in rt)))
    for m in mom: m["suite"] = s; allmom.append(m)
    if not os.path.exists(V + "screen.mkv"): print(s, "no video"); continue
    t0 = float(open(V + "video_start_wall.txt").read()); dur = dur_of(V + "screen.mkv"); dt = []
    for r in rows:
        a = float(r["wall_start"]) - t0; b = float(r["wall_end"]) - t0 if r["wall_end"] != "nan" else dur
        res = r["result"] + (" (collision-free)" if r["cf_success"] == "True" else ", %s contact(s)" % r["contacts"] if int(r["contacts"]) else "")
        tf = V + "label_%s.txt" % r["episode"]
        open(tf, "w").write("base_bc | %s | %s peds | max %s within 2.5 m | %s" % (r["stage"], r["peds_in_sim"], r["max_local_crowd"], res))
        dt.append("drawtext=fontfile=%s:textfile=%s:enable='between(t,%.2f,%.2f)':x=20:y=20:fontsize=24:fontcolor=white:box=1:boxcolor=black@0.65:boxborderw=10" % (F, tf, a, b))
    out = SH + "/base_bc_%s.mp4" % s
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", V + "screen.mkv", "-vf", ",".join(dt) + ",scale=1280:-2", "-c:v", "libx264",
                           "-preset", "veryfast", "-crf", "26", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out])
    print(s, "video", out, os.path.getsize(out))
w = csv.DictWriter(open(OPS + "/summary.csv", "w"), fieldnames=list(summary[0])); w.writeheader(); w.writerows(summary)
w = csv.DictWriter(open(OPS + "/moments_all.csv", "w"), fieldnames=["suite"] + [k for k in allmom[0] if k != "suite"]) if allmom else None
if w: w.writeheader(); w.writerows(allmom)
# clips: dense passes with a video time, best first (most peds, then longest), at most one per stage
cand = sorted([m for m in allmom if m["kind"] == "dense_pass" and m["video_t_start"] != ""],
              key=lambda m: (-int(m["peds_2p5m_max"]), -float(m["length_s"])))
picked, seen = [], set()
for s in SUITES:  # first the best of each suite, then fill up to 6 by the same ranking
    b = [m for m in cand if m["suite"] == s]
    if b: picked.append(b[0]); seen.add((s, b[0]["stage"]))
for m in cand:
    if len(picked) >= 6: break
    if (m["suite"], m["stage"]) in seen: continue
    seen.add((m["suite"], m["stage"])); picked.append(m)
for i, m in enumerate(picked, 1):
    V = R + m["suite"] + "/video/screen.mkv"
    a, b = float(m["video_t_start"]), float(m["video_t_end"])
    rtf = (float(m["t_end_s"]) - float(m["t_start_s"])) / max(b - a, 1e-3)  # sim s per video s in this stretch
    pad = 1.5 / max(rtf, 0.05)  # 1.5 sim s before/after
    s0 = max(0, a - pad); L = min(b + pad - s0, 15 * 1 / max(rtf, 0.05))  # <= 15 s after speed-up to real time
    sp = max(rtf, 0.05)
    tf = R + "clip_label_%d.txt" % i
    open(tf, "w").write("base_bc | %s | t=%s-%s s | x%.1f to real time" % (m["stage"], m["t_start_s"], m["t_end_s"], 1 / sp))
    tf2 = R + "clip_label_%d_b.txt" % i; open(tf2, "w").write(m["description"])
    out = OPS + "/clips/moment%d_%s.mp4" % (i, m["stage"])
    vf = ("setpts=%.4f*PTS,scale=720:-2,drawtext=fontfile=%s:textfile=%s:x=8:y=8:fontsize=15:fontcolor=white:box=1:boxcolor=black@0.7:boxborderw=4,"
          "drawtext=fontfile=%s:textfile=%s:x=8:y=h-28:fontsize=15:fontcolor=white:box=1:boxcolor=black@0.7:boxborderw=4") % (sp, F, tf, F, tf2)
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-ss", "%.2f" % s0, "-t", "%.2f" % L, "-i", V, "-vf", vf, "-t", "15",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "28", "-an", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out])
    m["clip"] = os.path.basename(out); m["clip_video_src_s"] = "%.1f-%.1f" % (s0, s0 + L); m["clip_speedup"] = round(1 / sp, 2)
    print("clip", out, os.path.getsize(out), "src", m["clip_video_src_s"], "x%.2f" % (1 / sp))
json.dump(picked, open(OPS + "/clips/clips.json", "w"), indent=1)
for r in summary: print(r)
