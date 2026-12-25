# T040 (silverbolt): make_clips_t037.py with the banner and output names changed, plus a per-episode RTF CSV (rtf_per_episode.csv in <full_out_dir>).
# T037 (silverbolt): make_clips_t036.py with only the banner (merged-suite part name) and output names changed.
# T036 (silverbolt): make_clips_t032.py with only the banner (env name) and output names changed (Dean's v7 without group code).
# T032 (silverbolt): jazz make_clips_t043.py with only the machine label and output names changed (stages 7-10 of best_case_MGS_scenarios_1221_v5).
# T043 (jazz): make_clips_t042.py with best_case_v5 labels and file names (all 10 stages of best_case_MGS_scenarios_1221_v5).
# T040 (jazz): labelled contact clips + full labelled video from the screen recording of ewan_daniel_v6v11_rec.
# Sim -> wall mapping: per episode, linear between its reset (wall, sim) and the next begin (wall, sim) from the
# session's episodes.csv (as make_video.py: wall times relative to video_start_wall.txt, sim s scaled by the RTF);
# the last episode uses the mean RTF of its stage's other episodes.
# Clip: first contact -6 s .. +6 s (video s), end extended to cover the whole first contact (+1 s), capped at 15 s.
# usage: python3 make_clips_t040.py <data_root> <scored_dir> <run> <clips_out> <full_out_dir>
import csv, subprocess, os, sys, glob
R, S, RUN, OUT, FULL = sys.argv[1:6]
V = R + "/video/"; os.makedirs(OUT, exist_ok=True); os.makedirs(FULL, exist_ok=True)
t0 = float(open(V + "video_start_wall.txt").read())
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", V + "screen.mkv"]).decode())
F = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
sess = sorted(glob.glob(R + "/il_gap_selection/dgap_*/episodes.csv"))
ev = [r for p in sess for r in csv.DictReader(open(p))]
resets = {int(r["episode"]): r for r in ev if r["event"] == "reset"}
begins = {int(r["episode"]): r for r in ev if r["event"] == "begin"}
eps = list(csv.DictReader(open(f"{S}/episodes_{RUN}.csv")))
cons = list(csv.DictReader(open(f"{S}/contacts_{RUN}.csv"))) if os.path.exists(f"{S}/contacts_{RUN}.csv") else []
rtf = {}
for e in eps:
    se = int(e["session_episode"]); r = resets[se]; n = begins.get(se + 1)
    if n:
        e["rtf"] = (float(n["sim_time"]) - float(r["sim_time"])) / (float(n["wall_time"]) - float(r["wall_time"]))
        rtf.setdefault(e["stage"], []).append(e["rtf"])
for e in eps:
    if "rtf" not in e: L = rtf.get(e["stage"]) or [x for v in rtf.values() for x in v]; e["rtf"] = sum(L) / len(L); e["rtf_est"] = 1
    r = resets[int(e["session_episode"])]
    e["w0"], e["s0"] = float(r["wall_time"]) - t0, float(r["sim_time"])
def vt(e, sim):  # sim time (s, absolute) -> video seconds
    return e["w0"] + (sim - e["s0"]) / e["rtf"]
byse = {e["session_episode"]: e for e in eps}
SCEN = {f"v{n}": f"0_50ped_middle_start_v{n}" for n in range(2, 12)}
def base(e): return f"silverbolt | DynamicGap | pedsim ff 0 | hard_1224 part (silverbolt) | {e['stage']} ({e['scenario']}) | episode {e['episode']}"
GP = "global planner: static map only (no dynamic agents in the global costmap)"
def esc(s): return s.replace(":", r"\:").replace("'", "")
def dt(text, y, color="white", en=None, size=22):
    s = f"drawtext=fontfile={F}:text='{esc(text)}':x=16:y={y}:fontsize={size}:fontcolor={color}:box=1:boxcolor=black@0.65:boxborderw=8"
    return s + (f":enable='between(t,{en[0]:.2f},{en[1]:.2f})'" if en else "")
rows = []
for e in eps:
    if int(e["contacts"]) == 0: continue
    se = e["session_episode"]; C = [c for c in cons if c["session_episode"] == se]
    c1 = min(C, key=lambda c: float(c["t"]))
    ca, cb = vt(e, float(c1["sim_time"])), vt(e, float(c1["sim_time"]) + float(c1["length_s"]))
    s = max(0.0, ca - 6); t_end = min(max(ca + 6, cb + 1), s + 15, dur); L = t_end - s
    name = f"t040_silverbolt_hard_{e['stage']}_ep{int(e['episode']):02d}_contact_t{float(c1['t']):.1f}.mp4"
    f = [dt(base(e) + f" | CONTACT at t={float(c1['t']):.1f} s", 14, size=18),
         dt(f"{e['result']}, {e['contacts']} contact(s) in episode, first: ped {c1['ped_id']} min {float(c1['min_m']):.2f} m, robot {float(c1['robot_speed_at_start']):.2f} m/s", 48, size=18)]
    for c in C:  # red badge while each contact is on (clip-relative)
        a, b = vt(e, float(c["sim_time"])) - s, vt(e, float(c["sim_time"]) + float(c["length_s"])) - s
        if b + 0.4 > 0 and a < L: f.append(dt(f"CONTACT (<=0.55 m) t={float(c['t']):.1f} s", 88, "red", (a, b + 0.4), 24))
    f.append(dt(GP, "h-44", "yellow", size=20))
    vf = ",".join(f) + ",scale=1280:-2"
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{s:.2f}", "-i", V + "screen.mkv", "-t", f"{L:.2f}", "-vf", vf,
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "26", "-pix_fmt", "yuv420p", "-an", "-movflags", "+faststart", OUT + "/" + name])
    sz = os.path.getsize(OUT + "/" + name)
    rows.append(dict(clip=name, stage=e["stage"], episode=e["episode"], result=e["result"], contacts=e["contacts"], first_contact_t=c1["t"],
                     contact_len_s=c1["length_s"], min_m=c1["min_m"], video_from_s=round(s, 2), length_s=round(L, 2), rtf=round(e["rtf"], 3),
                     rtf_estimated=e.get("rtf_est", 0), bytes=sz))
    print(name, f"video {s:.1f}+{L:.1f}s", sz)
if rows:
    with open(OUT + "/clips.csv", "w") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
# full labelled video
f = []
for i, e in enumerate(eps):
    a = e["w0"]; nb = begins.get(int(e["session_episode"]) + 1); b = float(nb["wall_time"]) - t0 if nb else dur
    lab = base(e) + f" | {e['result']}" + (f", {e['contacts']} contact(s), first at t={float(e['first_contact_s']):.1f} s" if int(e["contacts"]) else ", no contact")
    f.append(dt(lab, 14, en=(a, b), size=17))
    for c in [c for c in cons if c["session_episode"] == e["session_episode"]]:
        ca, cb = vt(e, float(c["sim_time"])), vt(e, float(c["sim_time"]) + float(c["length_s"]))
        f.append(dt(f"CONTACT (<=0.55 m) t={float(c['t']):.1f} s", 50, "red", (ca, cb + 0.4), 26))
f.append(dt(GP, "h-44", "yellow", size=20))
open(FULL + "/filter_full.txt", "w").write(",".join(f) + ",scale=1280:-2")
subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", V + "screen.mkv", "-filter_script:v", FULL + "/filter_full.txt",
                       "-c:v", "libx264", "-preset", "veryfast", "-crf", "26", "-pix_fmt", "yuv420p", "-an", "-movflags", "+faststart",
                       FULL + "/t040_silverbolt_hard_1224_part_full_labelled.mp4"])
for e in eps: print(e["stage"], e["episode"], e["result"], f"video {e['w0']:.1f}s", f"rtf {e['rtf']:.3f}")
with open(FULL + "/rtf_per_episode.csv", "w") as fh:
    w = csv.writer(fh); w.writerow(["session_episode", "stage", "episode", "result", "contacts", "rtf", "rtf_estimated"])
    for e in eps: w.writerow([e["session_episode"], e["stage"], e["episode"], e["result"], e["contacts"], round(e["rtf"], 3), e.get("rtf_est", 0)])
