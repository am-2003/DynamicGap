# final10 v2 stitched video (12/24): one DynamicGap episode per stage from this PC's final10v2 run, with the RViz recording
# as is (softmax shadow labels, purple plan, global-planner line) plus a banner naming the PC / stage / episode, red badges
# during each contact (<= 0.55 m), and a 3 s title card per stage. Episode choice: a contact episode, closest contact first
# (else the closest pass). Episodes over 45 s of video play at 2x (said on the card). Runs in il_aditya (ffmpeg 4.2), niced.
# usage: python3 make_v2video.py <data_root> <scored_dir> <run> <out_dir> <PC>
import csv, subprocess, os, sys, glob
R, S, RUN, OUT, PC = sys.argv[1:6]; OUT = os.path.abspath(OUT); V = R + "/video/"; os.makedirs(OUT, exist_ok=True)
have = lambda p: os.path.exists(p) and os.path.getsize(p) > 10000  # reuse parts already encoded
F = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
t0 = float(open(V + "video_start_wall.txt").read())
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", V + "screen.mkv"]).decode())
sess = max(glob.glob(R + "/il_gap_selection/dgap_*/episodes.csv"), key=os.path.getsize)
ev = list(csv.DictReader(open(sess)))
resets = {int(r["episode"]): r for r in ev if r["event"] == "reset"}; begins = {int(r["episode"]): r for r in ev if r["event"] == "begin"}
eps = list(csv.DictReader(open(f"{S}/episodes_{RUN}.csv"))); cons = list(csv.DictReader(open(f"{S}/contacts_{RUN}.csv")))
for e in eps:
    se = int(e["session_episode"]); r = resets[se]; n = begins.get(se + 1)
    e["w0"], e["s0"] = float(r["wall_time"]) - t0, float(r["sim_time"])
    e["w1"] = float(n["wall_time"]) - t0 if n else dur
    e["rtf"] = (float(n["sim_time"]) - e["s0"]) / (e["w1"] - e["w0"]) if n else None
L = [e["rtf"] for e in eps if e["rtf"]]; mr = sum(L) / len(L)
for e in eps: e["rtf"] = e["rtf"] or mr
vt = lambda e, sim: e["w0"] + (sim - e["s0"]) / e["rtf"]
ORDER = ["dean_clusters_6x4_tight_sp0.65_v7_nogroups_w062_g1", "dean_clusters_6x4_tight_sp0.65_v7_nogroups_m1_w062_g1", "col_headon_v6_1",
         "amended_1224_10_boxedin_bc4v3bc8_s3", "amended_1224_9_pinned_v4bc7_s3", "amended_1224_5_nwstream_v11_f1",
         "amended_1224_8_crossstream_v4bc7_s3", "amended_1224_2_midcross_v6_s3", "amended_1224_10_boxedin_bc4v3bc8_m1_s3",
         "amended_1224_9_pinned_v4bc7_m1_s4"]
DESC = ["Dean's clusters (wider gaps): slow westbound clusters + a fast pedestrian wall", "Dean's clusters, mirrored",
        "Head-on: a pedestrian walks straight at the robot", "Boxed-in: wandering crowd around the robot's route",
        "Pinned: pedestrians close in around the robot mid-route", "NW stream: westbound stream crossing from the left",
        "Cross stream: a crowd crossing the route", "Midcross: a crossing stream mid-route", "Boxed-in, mirrored", "Pinned, mirrored"]
DG100 = [7, 10, 10, 3, 5, 1, 4, 5, 2, 3]  # contact episodes /10, jazz + silverbolt v2
def esc(s): return s.replace("\\", "").replace(":", r"\:").replace("'", "").replace("%", r"\%")
def dt(text, x, y, size, color="white", font=F, box=True, en=None):
    s = f"drawtext=fontfile={font}:text='{esc(text)}':x={x}:y={y}:fontsize={size}:fontcolor={color}"
    if box: s += ":box=1:boxcolor=black@0.65:boxborderw=8"
    return s + (f":enable='between(t,{en[0]:.2f},{en[1]:.2f})'" if en else "")
ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "27", "-pix_fmt", "yuv420p", "-r", "20", "-an", "-threads", "2"]
NI = ["nice", "-n", "19"]
parts, rows = [], []
for i, st in enumerate(ORDER):
    E = [e for e in eps if e["stage"] == st]
    if not E: print("no episodes for", st); continue
    con = [e for e in E if int(e["contacts"]) > 0]
    e = min(con or E, key=lambda e: float(e["min_ped_m"]))
    C = [c for c in cons if c["session_episode"] == e["session_episode"]]
    a, b = max(0.0, e["w0"] - 0.3), min(dur, e["w1"] + 0.3); L = b - a; sp = 1  # Abdel 12/25: always 1x
    res = f"{e['result']}, " + (f"{len(C)} contact(s), closest {float(e['min_ped_m']):.2f} m" if C else f"no contact, closest pass {float(e['min_ped_m']):.2f} m")
    card = os.path.join(OUT, f"c{i:02d}.mp4"); clip = os.path.join(OUT, f"e{i:02d}.mp4")
    cf = ",".join([dt(f"Stage {i+1}/10", 60, 230, 40, "white", box=False), dt(st, 60, 300, 26, "yellow", box=False),
                   dt(DESC[i], 60, 360, 26, "white", FR, False),
                   dt(f"DynamicGap contact episodes on this stage: {DG100[i]}/10 (jazz + silverbolt)", 60, 440, 26, "white", FR, False),
                   dt(f"Shown: {PC} episode {e['episode']} - {res}", 60, 500, 26, "white", FR, False),
                   dt("Played at 2x" if sp == 2 else "Played at 1x", 60, 560, 26, "orange" if sp == 2 else "white", FR, False)])
    have(card) or subprocess.check_call(NI + ["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "color=c=0x101820:s=1280x960:r=20:d=3", "-vf", cf] + ENC + [card])
    f = [dt(f"{PC} | DynamicGap | final10 v2 | {st} | ep {e['episode']} | {res}", 16, 14, 17)]
    for c in C:
        ca, cb = vt(e, float(c["sim_time"])) - a, vt(e, float(c["sim_time"]) + float(c["length_s"])) - a
        f.append(dt(f"CONTACT (<=0.55 m) t={float(c['t']):.1f} s, ped {c['ped_id']}", 16, 50, 26, "red", en=(ca, cb + 0.4)))
    f.append(dt("purple = DynamicGap plan | labels = softmax over gaps | global planner: static map only", 16, "h-44", 18, "yellow"))
    vf = ",".join(f) + ",scale=1280:960" + (",setpts=PTS/2" if sp == 2 else "")
    have(clip) or subprocess.check_call(NI + ["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{a:.2f}", "-t", f"{L:.2f}", "-i", V + "screen.mkv", "-vf", vf] + ENC + [clip])
    parts += [card, clip]; rows.append(dict(n=i + 1, stage=st, episode=e["episode"], result=e["result"], contacts=len(C), min_m=e["min_ped_m"],
                                            video_from=round(a, 2), video_len=round(L, 2), speed=sp))
    print(i + 1, st, "ep", e["episode"], res, f"{L:.0f}s at {sp}x")
end = os.path.join(OUT, "end.mp4")
ef = ",".join([dt("final10 v2: DynamicGap, 100 episodes (jazz + silverbolt)", 60, 360, 34, "white", box=False),
               dt("50/100 episodes with pedestrian contact; all 100 reached the goal", 60, 430, 28, "white", FR, False),
               dt("Human MGS on Dean x2, head-on, boxed-in x2: 0/14 contact", 60, 480, 28, "white", FR, False)])
subprocess.check_call(NI + ["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "color=c=0x101820:s=1280x960:r=20:d=4", "-vf", ef] + ENC + [end])
open(OUT + "/list.txt", "w").write("".join(f"file '{p}'\n" for p in parts + [end]))
fin = os.path.join(OUT, f"final10v2_dg_stitched_{PC}.mp4")
subprocess.check_call(NI + ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", OUT + "/list.txt", "-c", "copy", "-movflags", "+faststart", fin])
with open(OUT + "/episodes_used.csv", "w") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print("DONE", fin, os.path.getsize(fin) // 1000000, "MB")
