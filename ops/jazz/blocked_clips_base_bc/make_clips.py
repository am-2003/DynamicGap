# T023 (jazz): cut the chosen blocked-weave moments from the T022 suite recordings, played at sim real time.
# Clip window (sim s): start = max(0.3, t1 - 2), end = max(t2 + 3, start + 8), capped at start + 15, and trimmed to the
# contact-free span around the moment (no sample with closest <= 0.55 m in the clip).
# Sim -> video time is linear inside the episode (reset wall/sim -> next begin wall/sim), as in T022 score_explore.py.
# usage (in il_aditya, in t023_blocked/): python3 make_clips.py <ranks, 1-based in the passing list, comma-separated> <out_dir>
import sys, csv, os, subprocess, json
sys.path.insert(0, "/root/arena_ws/src/planners/dynamic_gap/il_tools")
import il_bags
R = "/root/il_data/base_bc_explore/"; F = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
ranks = [int(x) for x in sys.argv[1].split(",")]; OUT = sys.argv[2]; DRY = len(sys.argv) > 3; os.makedirs(OUT, exist_ok=True)
P = [m for m in csv.DictReader(open("all_runs.csv")) if m["passes"] == "True"]
TL = list(csv.DictReader(open("blocked_timeline.csv")))
rows = []
for k, r in enumerate(ranks, 1):
    m = P[r - 1]; s, e = m["suite"], int(m["episode"]); t1, t2 = float(m["t_start"]), float(m["t_end"])
    S = [x for x in TL if x["suite"] == s and int(x["episode"]) == e]; tmax = float(S[-1]["t_s"])
    C = [float(x["t_s"]) for x in S if float(x["closest"]) <= 0.55]  # contact samples
    lo = max([c for c in C if c < t1] + [0.1]) + 0.2; hi = min([c for c in C if c > t2] + [tmax + 0.2]) - 0.2  # contact-free span
    a = max(0.3, t1 - 2, lo); b = min(max(t2 + 3, a + 8), a + 15, hi, tmax)
    W = [x for x in S if a <= float(x["t_s"]) <= b]
    clip_closest = min(float(x["closest"]) for x in W)
    va, vb = float(m["video_ep_start"]), float(m["video_ep_end"]); te = tmax + 0.02  # episode sim span ~ [0, tmax]
    # sim t (from reset) -> video t; video_ep_start/end correspond to reset and next begin (sim span = episode length)
    d = il_bags.episode_spans(il_bags.load_episode_events([R + s + "/il_gap_selection/" + x for x in sorted(os.listdir(R + s + "/il_gap_selection")) if x.startswith("dgap_")][0]))
    A, B = d[e]; L = B - A
    v = lambda t: va + t * (vb - va) / L
    s0, s1 = v(a), v(b); speed = (b - a) / (s1 - s0)  # sim s per video s
    if DRY: print(r, m["stage"], t1, t2, "clip", round(a, 1), round(b, 1), "len", round(b - a, 1), "closest", round(clip_closest, 3)); continue
    lab = "base_bc | %s | t=%.1f-%.1f s (blocked %.1f-%.1f) | x%.1f to real time" % (m["stage"], a, b, t1, t2, 1 / speed)
    desc = "up to %s peds on the direct line (mean %s), turns %.0f deg off it, closest %.2f m" % (m["max_blocked"], m["mean_blocked"], float(m["max_detour_deg"]), clip_closest)
    open("lab%d.txt" % k, "w").write(lab); open("desc%d.txt" % k, "w").write(desc)
    out = OUT + "/blocked%d_%s_t%.0f.mp4" % (k, m["stage"][3:], t1)
    vf = ("setpts=%.4f*PTS,scale=720:-2,drawtext=fontfile=%s:textfile=lab%d.txt:x=8:y=8:fontsize=14:fontcolor=white:box=1:boxcolor=black@0.7:boxborderw=4,"
          "drawtext=fontfile=%s:textfile=desc%d.txt:x=8:y=h-26:fontsize=14:fontcolor=white:box=1:boxcolor=black@0.7:boxborderw=4") % (speed, F, k, F, k)
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-ss", "%.2f" % s0, "-t", "%.2f" % (s1 - s0), "-i", R + s + "/video/screen.mkv",
                           "-vf", vf, "-r", "30", "-c:v", "libx264", "-preset", "veryfast", "-crf", "27", "-an", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out])
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out]).decode())
    rows.append(dict(clip=os.path.basename(out), suite=s, stage=m["stage"], peds=m["peds"], t_start_s=t1, t_end_s=t2, clip_t_start_s=round(a, 1), clip_t_end_s=round(b, 1),
                     max_blocked=m["max_blocked"], mean_blocked=m["mean_blocked"], max_detour_deg=m["max_detour_deg"], closest_m=m["closest_win_m"],
                     clip_closest_m=round(clip_closest, 3), score=m["score"], clip_s=round(dur, 1), speedup=round(1 / speed, 2), size_mb=round(os.path.getsize(out) / 1e6, 2),
                     video_src_s="%.1f-%.1f" % (s0, s1)))
    print(rows[-1])
json.dump(rows, open(OUT + "/clips.json", "w"), indent=1)
