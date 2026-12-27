# MGS vs DynamicGap side-by-side through the whole final suite (Aditya 12/27). Runs in il_aditya, niced.
# Per environment (suite order): left = your MGS drive (full episode), right = a DynamicGap episode of the same environment from
# this PC's final-suite recordings (full episode; one with a contact where DG had any, closest contact first). Both play at 1x
# from the episode start; whichever finishes first freezes on its last frame with its result, and the video moves to the next
# environment only when both have finished. RViz recordings as is (purple plan, softmax labels on DG), red CONTACT badges.
# usage: python3 make_sbs_video.py <out_dir> <PC> <mgs_data_dir> <dg_data_dir>:<run> [...]
import csv, subprocess, os, sys, glob, re
OUT, PC, MGS = os.path.abspath(sys.argv[1]), sys.argv[2], sys.argv[3].rstrip("/"); os.makedirs(OUT, exist_ok=True)
DGS = [s.split(":") for s in sys.argv[4:]]
F = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "26", "-pix_fmt", "yuv420p", "-r", "20", "-an", "-threads", "2"]; NI = ["nice", "-n", "19"]
W, H, TOP = 1920, 820, 100
SUITE = re.findall(r"name: (\S+)", open("/root/share/final10/final9_sbs_drive.yaml").read())
DG_SUITE = {"dean_clusters_6x4_tight_sp0.65_v7_nogroups_w062_g1": "18/25", "dean_clusters_6x4_tight_sp0.65_v7_nogroups_m1_w062_g1": "23/25",
            "amended_1224_10_boxedin_bc4v3bc8_s3_rw": "13/25", "amended_1224_9_pinned_v4bc7_s3_ps": "8/25", "amended_1224_5_nwstream_v11_f1_ps": "4/25",
            "amended_1224_8_crossstream_v4bc7_s3_ps": "11/25", "amended_1224_2_midcross_v6_s3_rw": "3/25",
            "amended_1224_10_boxedin_bc4v3bc8_m1_s3_rw": "7/25", "amended_1224_9_pinned_v4bc7_m1_s5_ps": "7/25"}
def nice(st):
    if st.startswith("dean"): n = "Dean's clusters"
    else: n = {"boxedin": "Boxed-in", "pinned": "Pinned", "nwstream": "Northwest stream", "crossstream": "Cross stream", "midcross": "Mid-route crossers"}.get(st.split("_")[3], st.split("_")[3])
    return n + (", mirrored" if "_m1_" in st else "")
def esc(s): return s.replace("\\", "").replace(":", r"\:").replace("'", "\u2019")
def dt(text, x, y, size, color="white", font=F, box=True, en=None):
    s = f"drawtext=fontfile={font}:text='{esc(text)}':x={x}:y={y}:fontsize={size}:fontcolor={color}:expansion=none"
    if box: s += ":box=1:boxcolor=black@0.65:boxborderw=8"
    return s + (f":enable='between(t,{en[0]:.2f},{en[1]:.2f})'" if en else "")
def card(path, lines, d=3):
    vf = ",".join(dt(t, 80, 180 + 64 * i, sz, col, fn, False) for i, (t, sz, col, fn) in enumerate(lines))
    subprocess.check_call(NI + ["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"color=c=0x101820:s={W}x{H}:r=20:d={d}", "-vf", vf] + ENC + [path])

def load(R, run, tag):  # score every session of a run, return episodes with their video windows and contact times
    V = R + "/video/"; t0 = float(open(V + "video_start_wall.txt").read()); eps = []
    for i, d in enumerate(sorted(glob.glob(R + "/il_gap_selection/dgap_*"))):
        S = f"{OUT}/scored/{tag}_{i}"
        if not os.path.exists(f"{S}/episodes_{run}.csv"):
            subprocess.call(NI + ["python3", "score_t038.py", run, d, S], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if not os.path.exists(f"{S}/episodes_{run}.csv"): continue
        ev = list(csv.DictReader(open(d + "/episodes.csv")))
        resets = {int(r["episode"]): r for r in ev if r["event"] == "reset"}; begins = {int(r["episode"]): r for r in ev if r["event"] == "begin"}
        cs = list(csv.DictReader(open(f"{S}/contacts_{run}.csv"))) if os.path.exists(f"{S}/contacts_{run}.csv") else []
        for e in csv.DictReader(open(f"{S}/episodes_{run}.csv")):
            se = int(e["session_episode"]); r = resets[se]; n = begins.get(se + 1); s0, w0 = float(r["sim_time"]), float(r["wall_time"]) - t0
            if n: rtf = (float(n["sim_time"]) - s0) / (float(n["wall_time"]) - t0 - w0)
            else:   # last episode of its launch (one launch per environment): the bag closes when the launch stops
                bags = glob.glob(d + "/*.bag*"); wend = max(map(os.path.getmtime, bags)) - t0 if bags else 0
                rtf = float(e["duration_s"]) / (wend - w0) if wend > w0 + 1 else 0.6
            rtf = rtf if 0.05 < rtf < 3 else 0.6
            eps.append(dict(V=V + "screen.mkv", stage=e["stage"], w0=w0, dur=float(e["duration_s"]) / rtf, rtf=rtf, result=e["result"],
                            n=int(e["contacts"]), min=float(e["min_ped_m"]), ep=e["episode"], run=run,
                            ct=[float(c["t"]) / rtf for c in cs if int(c["session_episode"]) == se]))
    return eps
M = load(MGS, "mgs", "mgs"); D = []
for R, run in DGS: D += load(R, run, run)
print(f"MGS episodes {len(M)}, DynamicGap episodes {len(D)}", flush=True)

parts = [os.path.join(OUT, "intro.mp4")]
card(parts[0], [("Human gap selection (MGS) vs DynamicGap, full drive through the final suite", 40, "white", F),
                ("Left: human (MGS) drive   |   Right: DynamicGap, same environment, same start and goal", 28, "white", FR),
                ("Both play at 1x from the start of the episode; the next environment starts only when both have finished", 26, "white", FR),
                ("For each environment, DynamicGap's episode shown is one where it touched a pedestrian, when it had any", 26, "white", FR),
                ("Final suite overall: DynamicGap 94/225 contact episodes (42%)   vs   MGS 8/45 (18%)", 30, "yellow", F)], 7)
rows = []
for k, st in enumerate(SUITE):
    m = [e for e in M if e["stage"] == st]; d = [e for e in D if e["stage"] == st]
    if not m or not d: print("skip (no MGS or no DG episode):", st, len(m), len(d), flush=True); continue
    m = sorted(m, key=lambda e: (e["result"] != "GOAL", e["n"]))[0]
    hit = [e for e in d if e["n"] > 0]; g = sorted(hit, key=lambda e: e["min"])[0] if hit else sorted(d, key=lambda e: e["result"] != "GOAL")[0]
    L = max(m["dur"], g["dur"]) + 1.5
    c = os.path.join(OUT, f"t{k:02d}.mp4"); v = os.path.join(OUT, f"v{k:02d}.mp4")
    card(c, [(f"Environment {k+1} of {len(SUITE)}: {nice(st)}", 44, "white", F), (st, 24, "white", FR),
             (f"DynamicGap contact episodes here in the final suite: {DG_SUITE.get(st, '?')}", 28, "yellow", F)])
    def side(e, who, col):
        res = f"{who} finished: {e['result']}, " + (f"{e['n']} contact(s)" if e["n"] else "no contact")
        f = ["fps=20", "scale=960:720:force_original_aspect_ratio=decrease", "pad=960:720:(ow-iw)/2:(oh-ih)/2:color=black", "setpts=PTS-STARTPTS", f"tpad=stop_mode=clone:stop_duration={L - e['dur'] + 1:.2f}", f"trim=duration={L:.2f}",
             dt(who, 14, 12, 30, col), dt(res, 14, "h-60", 26, "red" if e["n"] else "lime", en=(e["dur"], L + 1))]
        f += [dt("CONTACT", "w-200", 14, 34, "red", en=(t, t + 1.5)) for t in e["ct"]]
        return ",".join(f)
    fc = (f"[0:v]{side(m, 'Human (MGS)', 'cyan')}[l];[1:v]{side(g, 'DynamicGap', 'yellow')}[r];[l][r]hstack,"
          f"pad={W}:{H}:0:{TOP}:color=0x101820,{dt(f'{k+1}/{len(SUITE)}  {nice(st)}', 20, 18, 34, 'white', F, False)},"
          f"{dt('next environment starts when both have finished  |  1x  |  purple = plan', 20, 62, 22, 'white', FR, False)}[o]")
    subprocess.check_call(NI + ["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{max(0, m['w0']):.2f}", "-t", f"{m['dur'] + 0.5:.2f}", "-i", m["V"],
                                "-ss", f"{max(0, g['w0']):.2f}", "-t", f"{g['dur'] + 0.5:.2f}", "-i", g["V"], "-filter_complex", fc, "-map", "[o]"] + ENC + [v])
    parts += [c, v]
    rows.append(dict(n=k + 1, stage=st, mgs_result=m["result"], mgs_contacts=m["n"], mgs_s=round(m["dur"], 1),
                     dg_run=g["run"], dg_episode=g["ep"], dg_result=g["result"], dg_contacts=g["n"], dg_s=round(g["dur"], 1)))
    print(k + 1, nice(st), "| MGS", m["result"], m["n"], "| DG", g["run"], "ep", g["ep"], g["result"], g["n"], flush=True)
end = os.path.join(OUT, "end.mp4")
card(end, [("In this drive-through", 36, "white", F),
           (f"Human (MGS): {sum(r['mgs_contacts'] > 0 for r in rows)} of {len(rows)} environments with a contact", 30, "cyan", F),
           (f"DynamicGap (episodes shown): {sum(r['dg_contacts'] > 0 for r in rows)} of {len(rows)} with a contact", 30, "yellow", F),
           ("Final suite overall: DynamicGap 94/225 (42%) vs MGS 8/45 (18%), Fisher p = 0.002", 28, "white", FR),
           ("Where the IL model has to do better than DynamicGap: occluded pedestrians, pedestrians from behind, head-on", 26, "white", FR)], 7)
parts.append(end)
open(OUT + "/list.txt", "w").write("".join(f"file '{p}'\n" for p in parts))
fin = os.path.join(OUT, f"mgs_vs_dynamicgap_sbs_{PC}.mp4")
subprocess.check_call(NI + ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", OUT + "/list.txt", "-c", "copy", "-movflags", "+faststart", fin])
if rows:
    with open(OUT + "/episodes_used.csv", "w") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print("DONE", fin, os.path.getsize(fin) // 1000000, "MB")
