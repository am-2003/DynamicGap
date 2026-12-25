# T050 (jazz): stitched video of DynamicGap on the final 10 stages (no sim), cut from the full labelled videos
# of T049 (jazz) and T040 (silverbolt). One whole episode per stage (reset .. next begin), a 2.5 s title card before each,
# episodes longer than 45 s (video) sped up 2x, end card. Overlays of the source videos are kept as burned in.
# Episode windows in the full videos (= screen.mkv timeline):
#   jazz: from raw episodes.csv events (reset wall - video_start_wall .. next begin wall - video_start_wall), as make_clips_t049.py.
#   silverbolt: raw events are not on OneDrive; w0 (reset, video s) is recovered from T040 clips.csv (clip start = first contact - 6 s,
#   first contact video s = w0 + t/rtf), end = w0 + (end_sim - reset_sim)/rtf (rtf is defined reset -> next begin, so this is exact).
# usage (in container): python3 make_t050.py <ops_dir> <jazz_full.mp4> <sb_full.mp4> <work_dir> [crf] [width]
import csv, json, os, subprocess, sys
OPS, JF, SF, W = sys.argv[1:5]
CRF = sys.argv[5] if len(sys.argv) > 5 else "23"
WID = int(sys.argv[6]) if len(sys.argv) > 6 else 1280
HGT = WID * 3 // 4 // 2 * 2
os.makedirs(W, exist_ok=True)
F = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
T0J = 1798159556.792036853  # t049_rec/video/video_start_wall.txt
# (stage, pc, episode, one-line description)
STAGES = [
    ("dean_clusters_6x4_tight_sp0.65_v7_nogroups", "jazz", 0, "Dean's v7: westbound clusters vs fast eastbound wall"),
    ("dean_clusters_6x4_tight_sp0.65_v7_nogroups_m1", "silverbolt", 0, "Dean's v7 mirrored left-right: clusters vs fast wall"),
    ("col_headon_v6_1", "jazz", 0, "Head-on: a ped walks straight at the robot near its goal"),
    ("amended_1224_10_boxedin_bc4v3bc8", "jazz", 1, "Boxed in: robot hemmed in among peds (bc4 situation)"),
    ("amended_1224_9_pinned_v4bc7", "jazz", 2, "Pinned: robot caught in a ped cluster (v4, bc7)"),
    ("amended_1224_5_nwstream_v11", "silverbolt", 2, "v11: robot turns across the north-west crossing stream"),
    ("amended_1224_8_crossstream_v4bc7", "jazz", 1, "Crossing stream: robot cuts through a ped stream (v4, bc7)"),
    ("col_samedir_v11_1", "silverbolt", 0, "Same direction: peds moving along the robot's path (v11)"),
    ("amended_1224_10_boxedin_bc4v3bc8_m1", "silverbolt", 2, "Boxed in, mirrored left-right"),
    ("amended_1224_9_pinned_v4bc7_m1", "silverbolt", 0, "Pinned, mirrored left-right"),
]
SRC = {"jazz": "jazz T049 full labelled video (hard_1224 part jazz)", "silverbolt": "silverbolt T040 full labelled video (hard_1224 part silverbolt)"}
J, S = OPS + "/jazz/t049/results/", OPS + "/silverbolt/t040/"
jeps = list(csv.DictReader(open(J + "episodes_jazz_hard_1224.csv")))
seps = list(csv.DictReader(open(S + "results/episodes_silverbolt_hard_1224.csv")))
for e in seps:  # scorer shortened the nwstream stage name to v11
    e["score_stage"] = e["stage"]; e["stage"] = e["scenario"][:-5]
srtf = {r["session_episode"]: float(r["rtf"]) for r in csv.DictReader(open(S + "results/rtf_per_episode.csv"))}
sclips = list(csv.DictReader(open(S + "clips/clips.csv")))
ev = list(csv.DictReader(open(J + "raw_episodes_events.csv")))
resets = {int(r["episode"]): r for r in ev if r["event"] == "reset"}
begins = {int(r["episode"]): r for r in ev if r["event"] == "begin"}
def esc(s): return s.replace("\\", "\\\\").replace(":", r"\:").replace("'", "\u2019").replace(",", r"\,")
def tally(eps, st): E = [e for e in eps if e["stage"] == st]; return sum(int(e["contacts"]) > 0 for e in E), len(E)
rows, parts = [], []
for i, (st, pc, ep, desc) in enumerate(STAGES, 1):
    eps = jeps if pc == "jazz" else seps
    e = next(x for x in eps if x["stage"] == st and int(x["episode"]) == ep)
    se = int(e["session_episode"])
    if pc == "jazz":
        a = float(resets[se]["wall_time"]) - T0J; b = float(begins[se + 1]["wall_time"]) - T0J; src = JF
    else:
        rtf = srtf[str(se)]
        c = next(x for x in sclips if x["stage"] == e["score_stage"] and int(x["episode"]) == ep)
        a = float(c["video_from_s"]) + 6 - float(c["first_contact_t"]) / rtf
        assert float(c["video_from_s"]) > a - 0.5 + 1e-3, "clip start was clamped; w0 not recoverable"
        b = a + (float(e["end_sim_time"]) - float(e["reset_sim_time"])) / rtf; src = SF
    L = b - a; sp = 2.0 if L > 45 else 1.0
    nc, ne = tally(eps, st)
    con = int(e["contacts"]) > 0
    what = (f"{e['contacts']} contact(s), first at t={float(e['first_contact_s']):.1f} s, min ped dist {float(e['min_ped_m']):.2f} m" if con
            else f"no contact in any episode; closest pass shown (min ped dist {float(e['min_ped_m']):.2f} m)")
    lines = [(f"Stage {i}/10", 54, F, "white"), (st, 30, F, "yellow"), (desc, 28, FR, "white"),
             (f"Tonight (hard_1224 confirmation): {nc}/{ne} contact episodes on {pc}", 26, FR, "white"),
             (f"Shown: {pc}, episode {ep}: {e['result']}, {e['duration_s']} s sim, {what}", 22, FR, "white"),
             (f"Source: {SRC[pc]}, {L:.0f} s of video" + (f", played at 2x ({L/2:.0f} s)" if sp > 1 else ", real time (1x)"), 20, FR, "#bbbbbb")]
    ys = [HGT * 0.22, HGT * 0.34, HGT * 0.44, HGT * 0.56, HGT * 0.64, HGT * 0.74]
    sc = WID / 1280
    vf = ",".join(f"drawtext=fontfile={f}:text='{esc(t)}':x=(w-text_w)/2:y={int(y)}:fontsize={int(s*sc)}:fontcolor={c}:expansion=none"
                  for (t, s, f, c), y in zip(lines, ys))
    card = f"{W}/card{i:02d}.mp4"; clip = f"{W}/ep{i:02d}.mp4"
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"color=c=0x101820:s={WID}x{HGT}:r=20:d=2.5",
                           "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", CRF, "-pix_fmt", "yuv420p", card])
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{a:.3f}", "-t", f"{L:.3f}", "-i", src,
                           "-vf", f"setpts=PTS/{sp},scale={WID}:{HGT}", "-r", "20", "-c:v", "libx264", "-preset", "veryfast", "-crf", CRF,
                           "-pix_fmt", "yuv420p", "-an", clip])
    parts += [card, clip]
    rows.append(dict(n=i, stage=st, pc=pc, episode=ep, session_episode=se, result=e["result"], contact=int(con), contacts=e["contacts"],
                     first_contact_s=e["first_contact_s"], min_ped_m=e["min_ped_m"], sim_s=e["duration_s"], video_from_s=round(a, 2),
                     video_len_s=round(L, 2), speed=sp, shown_s=round(L / sp, 2), stage_contact_eps=f"{nc}/{ne}"))
    print(rows[-1])
end = f"{W}/card_end.mp4"
el = [("10 stages, 21/30 contact episodes in the test pass (70%)", 34, F, "yellow"),
      ("DynamicGap, static-map global planner, ped force factor 0, VMAX 0.25", 26, FR, "white")]
vf = ",".join(f"drawtext=fontfile={f}:text='{esc(t)}':x=(w-text_w)/2:y={int(y)}:fontsize={int(s*WID/1280)}:fontcolor={c}:expansion=none"
              for (t, s, f, c), y in zip(el, [HGT * 0.42, HGT * 0.52]))
subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"color=c=0x101820:s={WID}x{HGT}:r=20:d=4",
                       "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", CRF, "-pix_fmt", "yuv420p", end])
parts.append(end)
open(f"{W}/concat.txt", "w").write("".join(f"file '{os.path.basename(p)}'\n" for p in parts))
out = f"{W}/final10_dg_stitched.mp4"
subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{W}/concat.txt",
                       "-c", "copy", "-movflags", "+faststart", out])
with open(f"{W}/episodes_used_t050.csv", "w") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(out, os.path.getsize(out))
