# Collision-cause clips (Aditya 12/26): DynamicGap contacts from the final suite, grouped by cause (contact_causes_1226.py),
# in the 5 environments where the human driver (MGS) does far better, each clip 1x from 8 s before the contact to 3 s after,
# with the RViz recording as is (softmax labels, purple plan) plus a banner (PC, stage, episode, cause), a red CONTACT badge,
# and a card per clip saying what happened and how MGS did on that environment. Runs in il_aditya on silverbolt (niced).
# usage: python3 make_cause_video.py <out_dir> <PC> <causes.csv> <data_root>:<scored_dir>:<run> [...]
import csv, subprocess, os, sys, glob, collections
OUT, PC, CAUSES = os.path.abspath(sys.argv[1]), sys.argv[2], sys.argv[3]; os.makedirs(OUT, exist_ok=True)
F = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
EP = {}
for spec in sys.argv[4:]:
    R, S, RUN = spec.split(":"); V = R + "/video/"
    t0 = float(open(V + "video_start_wall.txt").read())
    sess = max(glob.glob(R + "/il_gap_selection/dgap_*/episodes.csv"), key=os.path.getsize)
    ev = list(csv.DictReader(open(sess)))
    resets = {int(r["episode"]): r for r in ev if r["event"] == "reset"}; begins = {int(r["episode"]): r for r in ev if r["event"] == "begin"}
    E = list(csv.DictReader(open(f"{S}/episodes_{RUN}.csv")))
    for e in E:
        se = int(e["session_episode"]); r = resets[se]; n = begins.get(se + 1)
        w0, s0 = float(r["wall_time"]) - t0, float(r["sim_time"]); w1 = float(n["wall_time"]) - t0 if n else None
        rtf = (float(n["sim_time"]) - s0) / (w1 - w0) if n else 0.6
        EP[(os.path.basename(R.rstrip('/')), se)] = dict(V=V, w0=w0, rtf=rtf, ep=e["episode"], stage=e["stage"])
SHINE = {"dean_clusters_6x4_tight_sp0.65_v7_nogroups_w062_g1": ("Dean's clusters", "0/5"),
         "dean_clusters_6x4_tight_sp0.65_v7_nogroups_m1_w062_g1": ("Dean's clusters, mirrored", "0/5"),
         "amended_1224_10_boxedin_bc4v3bc8_s3_rw": ("Boxed-in", "1/5"),
         "amended_1224_10_boxedin_bc4v3bc8_m1_s3_rw": ("Boxed-in, mirrored", "0/5"),
         "amended_1224_9_pinned_v4bc7_m1_s5_ps": ("Pinned, mirrored", "0/5")}
DG = {"dean_clusters_6x4_tight_sp0.65_v7_nogroups_w062_g1": "18/25", "dean_clusters_6x4_tight_sp0.65_v7_nogroups_m1_w062_g1": "23/25",
      "amended_1224_10_boxedin_bc4v3bc8_s3_rw": "13/25", "amended_1224_10_boxedin_bc4v3bc8_m1_s3_rw": "7/25", "amended_1224_9_pinned_v4bc7_m1_s5_ps": "7/25"}
WHY = {"occluded": "Occluded: the pedestrian was hidden behind another one and appeared < 1 s before contact",
       "from_behind": "From behind: a pedestrian caught up with the robot from behind",
       "head_on": "Head-on: the robot drove into a pedestrian walking towards it",
       "crossing": "Crossing: a pedestrian walked across the robot's path",
       "other": "Other: close quarters in a crowd (no single pattern)"}
C = [r for r in csv.DictReader(open(CAUSES)) if r["stage"] in SHINE and (r["run"], int(r["session_episode"])) in EP]
pick = []
for cause in ["occluded", "from_behind", "head_on", "crossing", "other"]:
    L = sorted([r for r in C if r["cause"] == cause], key=lambda r: float(r["min_m"]))
    seen = set()
    for r in L:                      # up to 2 per cause, different environments where possible, closest contacts first
        if r["stage"] in seen: continue
        pick.append(r); seen.add(r["stage"])
        if len(seen) == 2: break
def esc(s): return s.replace("\\", "").replace(":", r"\:").replace("'", "").replace("%", r"\%")
def dt(text, x, y, size, color="white", font=F, box=True, en=None):
    s = f"drawtext=fontfile={font}:text='{esc(text)}':x={x}:y={y}:fontsize={size}:fontcolor={color}"
    if box: s += ":box=1:boxcolor=black@0.65:boxborderw=8"
    return s + (f":enable='between(t,{en[0]:.2f},{en[1]:.2f})'" if en else "")
ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "27", "-pix_fmt", "yuv420p", "-r", "20", "-an", "-threads", "2"]; NI = ["nice", "-n", "19"]
def card(path, lines, d=4):
    vf = ",".join(dt(t, 60, 200 + 60 * i, sz, col, fn, False) for i, (t, sz, col, fn) in enumerate(lines))
    subprocess.check_call(NI + ["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"color=c=0x101820:s=1280x960:r=20:d={d}", "-vf", vf] + ENC + [path])
parts = []
intro = os.path.join(OUT, "intro.mp4")
card(intro, [("Where a human driver beats DynamicGap", 38, "white", F), ("Final suite, DynamicGap contacts by cause (silverbolt recordings)", 24, "white", FR),
             ("Shown only in environments where MGS (human gap selection) did far better:", 24, "white", FR),
             ("MGS 1/25 contact episodes vs DynamicGap 68/125 on these 5 environments", 26, "yellow", F),
             ("Clips play at 1x: 8 s before each contact to 3 s after", 22, "white", FR)], 6)
parts.append(intro); rows = []
for i, r in enumerate(pick):
    e = EP[(r["run"], int(r["session_episode"]))]; tc = float(r["t"]); vc = e["w0"] + tc / e["rtf"]
    a = max(0.0, vc - 8.0); L = 11.0   # 8 s of recording before the contact, 3 s after
    nm, mgs = SHINE[r["stage"]]
    c = os.path.join(OUT, f"c{i:02d}.mp4"); k = os.path.join(OUT, f"k{i:02d}.mp4")
    card(c, [(f"{i+1}. {WHY[r['cause']].split(':')[0]}", 40, "white", F), (WHY[r["cause"]].split(": ", 1)[1], 26, "white", FR),
             (f"Environment: {nm}", 26, "yellow", F), (f"DynamicGap contact episodes here: {DG[r['stage']]}   |   Human MGS: {mgs}", 26, "white", FR),
             (f"{PC} episode {e['ep']}, contact at t = {tc:.1f} s with {r['ped']}, closest {float(r['min_m']):.2f} m", 22, "white", FR)])
    f = [dt(f"{PC} | DynamicGap | {r['stage']} | ep {e['ep']} | cause: {r['cause']}", 16, 14, 17),
         dt(f"CONTACT ({float(r['min_m']):.2f} m, {r['ped']})", 16, 50, 28, "red", en=(vc - a, vc - a + 1.5)),
         dt(f"MGS on this environment: {mgs} contact episodes", 16, 92, 20, "yellow"),
         dt("purple = DynamicGap plan | labels = softmax over gaps | 1x", 16, "h-44", 18, "yellow")]
    subprocess.check_call(NI + ["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{a:.2f}", "-t", f"{L:.2f}", "-i", e["V"] + "screen.mkv", "-vf", ",".join(f) + ",scale=1280:960"] + ENC + [k])
    parts += [c, k]; rows.append(dict(n=i + 1, cause=r["cause"], stage=r["stage"], run=r["run"], episode=e["ep"], t=tc, ped=r["ped"], min_m=r["min_m"], video_from=round(a, 2)))
    print(i + 1, r["cause"], nm, "ep", e["ep"], f"t={tc:.1f}", r["min_m"], flush=True)
end = os.path.join(OUT, "end.mp4"); cnt = collections.Counter(r["cause"] for r in C)
card(end, [("DynamicGap contacts in these 5 environments, by cause", 30, "white", F)] +
     [(f"{k}: {cnt[k]}", 26, "white", FR) for k in ["occluded", "from_behind", "head_on", "crossing", "other"]] +
     [("Human MGS on the same environments: 1 contact episode in 25", 26, "yellow", F)], 6)
parts.append(end)
open(OUT + "/list.txt", "w").write("".join(f"file '{p}'\n" for p in parts))
fin = os.path.join(OUT, f"mgs_vs_dg_collision_causes_{PC}.mp4")
subprocess.check_call(NI + ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", OUT + "/list.txt", "-c", "copy", "-movflags", "+faststart", fin])
with open(OUT + "/clips_used.csv", "w") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print("DONE", fin, os.path.getsize(fin) // 1000000, "MB")
