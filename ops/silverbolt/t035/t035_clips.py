# T035 (silverbolt): stills, 30 s clips and the full labelled video from the screen recording of t035_canon_summer.
# Sim -> video mapping as make_clips_t032.py (jazz make_clips_t043.py): per episode, linear between its reset (wall, sim)
# and the next begin (wall, sim) from episodes.csv, wall relative to video_start_wall.txt; the last episode uses the mean
# RTF of the others. Clip: the episode's first 30 s of sim time, played back at sim speed (setpts scaled by the RTF) so it
# lasts 30 s. Stills: t = 2 s and t = 15 s (sim, from the reset) of the same episode. Episode per scenario: the first one
# whose own behaviour flag is set, else episode 0.
# usage: python3 t035_clips.py <data_root> <scored.csv> <stills_out> <clips_out> <full_out_dir>
import csv, subprocess, os, sys, glob
R, SC, STILLS, OUT, FULL = sys.argv[1:6]
V = R + "/video/"
for d in (STILLS, OUT, FULL):
    os.makedirs(d, exist_ok=True)
t0 = float(open(V + "video_start_wall.txt").read())
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", V + "screen.mkv"]).decode())
F = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
ev = [r for p in sorted(glob.glob(R + "/il_gap_selection/dgap_*/episodes.csv")) for r in csv.DictReader(open(p))]
resets = {int(r["episode"]): r for r in ev if r["event"] == "reset"}
begins = {int(r["episode"]): r for r in ev if r["event"] == "begin"}
eps = list(csv.DictReader(open(SC)))
rtfs = []
for e in eps:
    se = int(e["session_episode"]); r = resets[se]; n = begins.get(se + 1)
    if n:
        e["rtf"] = (float(n["sim_time"]) - float(r["sim_time"])) / (float(n["wall_time"]) - float(r["wall_time"])); rtfs.append(e["rtf"])
for e in eps:
    if "rtf" not in e: e["rtf"] = sum(rtfs) / len(rtfs); e["rtf_est"] = 1
    r = resets[int(e["session_episode"])]
    e["w0"], e["s0"] = float(r["wall_time"]) - t0, float(r["sim_time"])
def vt(e, ts): return e["w0"] + ts / e["rtf"]  # ts: sim s since the reset -> video s
FLAG = {"trapped": "trapped", "dense": "dense", "boxed_in": "boxed_in", "dead_end": "dead_end"}
VIDEO = {"2500": "25:00", "2658": "26:58", "2858": "28:58", "3533": "35:33"}
def kind(stage): return next(k for k in FLAG if stage.endswith(k))
def yn(v): return "yes" if str(v) == "1" else "no"
def base(e): return (f"silverbolt | DynamicGap | pedsim ff 0, VMAX 0.25 | {e['stage']} (summer video {VIDEO[e['stage'].split('_')[2]]}) "
                     f"| episode {e['episode']}")
def stat(e): return (f"{e['result']} {float(e['duration_s']):.0f} s | min ped {float(e['min_ped_m']):.2f} m | >=3 peds within 1.5 m "
                     f"{e['t_ge3_within_1p5_s']} s | progress {e['progress_m']} m | {kind(e['stage']).replace('_', ' ')} again: {yn(e[kind(e['stage'])])}")
GP = "global planner: static map only (the summer run had dynamic agents in the global planner)"
def esc(s): return s.replace(":", r"\:").replace("'", "").replace("%", r"\%")
def dt(text, y, color="white", en=None, size=18):
    s = f"drawtext=fontfile={F}:text='{esc(text)}':x=16:y={y}:fontsize={size}:fontcolor={color}:box=1:boxcolor=black@0.65:boxborderw=8"
    return s + (f":enable='between(t,{en[0]:.2f},{en[1]:.2f})'" if en else "")
rows = []
for st in dict.fromkeys(e["stage"] for e in eps):
    E = [e for e in eps if e["stage"] == st]
    e = next((x for x in E if x[kind(st)] == "1"), E[0])
    stem = f"t035_{st}_ep{int(e['episode']):02d}"
    for ts in (2.0, 15.0):
        vf = ",".join([dt(base(e), 14), dt(stat(e), 46), dt(f"t = {ts:.0f} s", 78, "cyan", size=24), dt(GP, "h-44", "yellow")]) + ",scale=1280:-2"
        subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{vt(e, ts):.2f}", "-i", V + "screen.mkv", "-frames:v", "1",
                               "-vf", vf, "-q:v", "3", f"{STILLS}/{stem}_t{ts:02.0f}s.jpg"])
    a = vt(e, 0.0); L = min(30.0 / e["rtf"], dur - a)
    vf = ",".join([dt(base(e), 14), dt(stat(e), 46), dt(GP, "h-44", "yellow")]) + f",scale=1280:-2,setpts=PTS*{e['rtf']:.4f}"
    name = f"{stem}_30s.mp4"
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{a:.2f}", "-i", V + "screen.mkv", "-t", f"{L:.2f}", "-vf", vf, "-r", "25",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "26", "-pix_fmt", "yuv420p", "-an", "-movflags", "+faststart", OUT + "/" + name])
    rows.append(dict(clip=name, stage=st, episode=e["episode"], result=e["result"], behaviour=kind(st), behaviour_again=e[kind(st)],
                     video_from_s=round(a, 2), recorded_s=round(L, 2), rtf=round(e["rtf"], 3), playback="sim speed (30 s)",
                     bytes=os.path.getsize(OUT + "/" + name)))
    print(name, f"video {a:.1f}+{L:.1f}s rtf {e['rtf']:.3f}")
with open(OUT + "/clips.csv", "w") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
f = []
for e in eps:
    a = e["w0"]; nb = begins.get(int(e["session_episode"]) + 1); b = float(nb["wall_time"]) - t0 if nb else dur
    f += [dt(base(e), 14, en=(a, b)), dt(stat(e), 46, en=(a, b))]
f.append(dt(GP, "h-44", "yellow"))
open(FULL + "/filter_full.txt", "w").write(",".join(f) + ",scale=1280:-2")
subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", V + "screen.mkv", "-filter_script:v", FULL + "/filter_full.txt",
                       "-c:v", "libx264", "-preset", "veryfast", "-crf", "26", "-pix_fmt", "yuv420p", "-an", "-movflags", "+faststart",
                       FULL + "/t035_silverbolt_canon_summer_full_labelled.mp4"])
for e in eps: print(e["stage"], e["episode"], e["result"], f"video {e['w0']:.1f}s", f"rtf {e['rtf']:.3f}")
