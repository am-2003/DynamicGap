# final9ps stitched video (12/25): make_v3video.py for the _ps stages (no peds within 5 m of the goal; Dean wall as before)
# final10 stitched video v3 (12/25, Abdel): like make_v2video.py but always 1x, head-on dropped, pinned_m1_s5 (v3 run), and
# several runs of this PC can be given. Card shows this PC's contact count per stage over the runs given.
# usage: python3 make_v3video.py <out_dir> <PC> <data_root>:<scored_dir>:<run> [...]
import csv, subprocess, os, sys, glob
OUT, PC = os.path.abspath(sys.argv[1]), sys.argv[2]; os.makedirs(OUT, exist_ok=True)
have = lambda p: os.path.exists(p) and os.path.getsize(p) > 10000
F = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
eps, cons = [], []
for spec in sys.argv[3:]:
    R, S, RUN = spec.split(":"); V = R + "/video/"
    if not os.path.exists(f"{S}/episodes_{RUN}.csv"): print("skip", spec); continue
    t0 = float(open(V + "video_start_wall.txt").read())
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", V + "screen.mkv"]).decode())
    sess = max(glob.glob(R + "/il_gap_selection/dgap_*/episodes.csv"), key=os.path.getsize)
    ev = list(csv.DictReader(open(sess)))
    resets = {int(r["episode"]): r for r in ev if r["event"] == "reset"}; begins = {int(r["episode"]): r for r in ev if r["event"] == "begin"}
    E = list(csv.DictReader(open(f"{S}/episodes_{RUN}.csv")))
    for c in csv.DictReader(open(f"{S}/contacts_{RUN}.csv")): c["key"] = RUN + c["session_episode"]; cons.append(c)
    for e in E:
        se = int(e["session_episode"]); r = resets[se]; n = begins.get(se + 1); e["key"] = RUN + e["session_episode"]; e["V"] = V; e["run"] = RUN
        e["w0"], e["s0"] = float(r["wall_time"]) - t0, float(r["sim_time"]); e["w1"] = float(n["wall_time"]) - t0 if n else dur
        e["rtf"] = (float(n["sim_time"]) - e["s0"]) / (e["w1"] - e["w0"]) if n else None
    L = [e["rtf"] for e in E if e["rtf"]]; mr = sum(L) / len(L)
    for e in E: e["rtf"] = e["rtf"] or mr
    eps += E
vt = lambda e, sim: e["w0"] + (sim - e["s0"]) / e["rtf"]
ORDER = ["dean_clusters_6x4_tight_sp0.65_v7_nogroups_w062_g1", "dean_clusters_6x4_tight_sp0.65_v7_nogroups_m1_w062_g1",
         "amended_1224_10_boxedin_bc4v3bc8_s3_rw", "amended_1224_9_pinned_v4bc7_s3_ps", "amended_1224_5_nwstream_v11_f1_ps",
         "amended_1224_8_crossstream_v4bc7_s3_ps", "amended_1224_2_midcross_v6_s3_rw", "amended_1224_10_boxedin_bc4v3bc8_m1_s3_rw",
         "amended_1224_9_pinned_v4bc7_m1_s5_ps"]
DESC = ["Dean's clusters (wider gaps): slow westbound clusters + a fast pedestrian wall", "Dean's clusters, mirrored",
        "Boxed-in: wandering crowd + mid-route crossers", "Pinned: pedestrians close in around the robot mid-route",
        "NW stream: westbound stream crossing from the left", "Cross stream: a crowd crossing the route",
        "Midcross: crossing streams mid-route", "Boxed-in, mirrored (mid-route crossers)", "Pinned, mirrored"]
def esc(s): return s.replace("\\", "").replace(":", r"\:").replace("'", "").replace("%", r"\%")
def dt(text, x, y, size, color="white", font=F, box=True, en=None):
    s = f"drawtext=fontfile={font}:text='{esc(text)}':x={x}:y={y}:fontsize={size}:fontcolor={color}"
    if box: s += ":box=1:boxcolor=black@0.65:boxborderw=8"
    return s + (f":enable='between(t,{en[0]:.2f},{en[1]:.2f})'" if en else "")
ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "27", "-pix_fmt", "yuv420p", "-r", "20", "-an", "-threads", "2"]
NI = ["nice", "-n", "19"]
parts, rows = [], []
N = len(ORDER)
for i, st in enumerate(ORDER):
    E = [e for e in eps if e["stage"] == st]
    if not E: print("no episodes for", st); continue
    con = [e for e in E if int(e["contacts"]) > 0]
    e = min(con or E, key=lambda e: float(e["min_ped_m"]))
    C = [c for c in cons if c["key"] == e["key"]]; V = e["V"]
    a, b = max(0.0, e["w0"] - 0.3), e["w1"] + 0.3; L = b - a; sp = 1  # Abdel 12/25: always 1x
    res = f"{e['result']}, " + (f"{len(C)} contact(s), closest {float(e['min_ped_m']):.2f} m" if C else f"no contact, closest pass {float(e['min_ped_m']):.2f} m")
    card = os.path.join(OUT, f"c{i:02d}.mp4"); clip = os.path.join(OUT, f"e{i:02d}.mp4")
    cf = ",".join([dt(f"Stage {i+1}/{N}", 60, 230, 40, "white", box=False), dt(st, 60, 300, 26, "yellow", box=False),
                   dt(DESC[i], 60, 360, 26, "white", FR, False),
                   dt(f"DynamicGap contact episodes on this stage ({PC}): {len(con)}/{len(E)}", 60, 440, 26, "white", FR, False),
                   dt(f"Shown: {PC} episode {e['episode']} - {res}", 60, 500, 26, "white", FR, False),
                   dt("Played at 1x (real time of the recording)", 60, 560, 26, "white", FR, False)])
    have(card) or subprocess.check_call(NI + ["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "color=c=0x101820:s=1280x960:r=20:d=3", "-vf", cf] + ENC + [card])
    f = [dt(f"{PC} | DynamicGap | final10 ({e['run']}) | {st} | ep {e['episode']} | {res}", 16, 14, 17)]
    for c in C:
        ca, cb = vt(e, float(c["sim_time"])) - a, vt(e, float(c["sim_time"]) + float(c["length_s"])) - a
        f.append(dt(f"CONTACT (<=0.55 m) t={float(c['t']):.1f} s, ped {c['ped_id']}", 16, 50, 26, "red", en=(ca, cb + 0.4)))
    f.append(dt("purple = DynamicGap plan | labels = softmax over gaps | global planner: static map only", 16, "h-44", 18, "yellow"))
    vf = ",".join(f) + ",scale=1280:960" + ("" if sp == 2 else "")
    have(clip) or subprocess.check_call(NI + ["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{a:.2f}", "-t", f"{L:.2f}", "-i", V + "screen.mkv", "-vf", vf] + ENC + [clip])
    parts += [card, clip]; rows.append(dict(n=i + 1, stage=st, episode=e["episode"], result=e["result"], contacts=len(C), min_m=e["min_ped_m"],
                                            video_from=round(a, 2), video_len=round(L, 2), speed=sp))
    print(i + 1, st, "ep", e["episode"], res, f"{L:.0f}s at {sp}x")
end = os.path.join(OUT, "end.mp4")
A = [e for e in eps if e["stage"] in ORDER]; nc = sum(int(e["contacts"]) > 0 for e in A)
ef = ",".join([dt(f"final9 (no peds near the goal): DynamicGap on {PC}", 60, 360, 34, "white", box=False),
               dt(f"{nc}/{len(A)} episodes with pedestrian contact on this PC; {sum(e['result'] == 'GOAL' for e in A)} reached the goal", 60, 430, 28, "white", FR, False),
               dt("Played at 1x throughout", 60, 480, 28, "white", FR, False)])
subprocess.check_call(NI + ["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "color=c=0x101820:s=1280x960:r=20:d=4", "-vf", ef] + ENC + [end])
open(OUT + "/list.txt", "w").write("".join(f"file '{p}'\n" for p in parts + [end]))
fin = os.path.join(OUT, f"final9ps_dg_stitched_1x_{PC}.mp4")
subprocess.check_call(NI + ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", OUT + "/list.txt", "-c", "copy", "-movflags", "+faststart", fin])
with open(OUT + "/episodes_used.csv", "w") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print("DONE", fin, os.path.getsize(fin) // 1000000, "MB")
