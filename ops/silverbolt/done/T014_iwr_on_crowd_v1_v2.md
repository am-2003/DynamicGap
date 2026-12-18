# T014: HG-IWR r14 on il_crowd_v1 and il_crowd_v2 (recorded)
Status: partially-done
When: 2026-12-18 14:20–16:23 EST on silverbolt (container clock is CST: 13:25–15:20)

Both suites were set up identically to jazz's and both ran once with video. However, **neither run finished all its
stages.** il_eval_model stops a run after a fixed wall-clock budget: 200 s per episode + 180 s, which is 56 min for v1
and 30 min for v2. On silverbolt the sim runs far slower than real time once there are 75 or more peds, so v1
ran stages 0–8 of 16 and v2 ran 7 of 8 plus a 26 s piece of the last one. I did not restart anything.

## Done
- Nothing was running before I started: campaign status "nothing running", and no roslaunch, il_eval, rviz or rosmaster processes.
- A1: downloaded `il_tools/il_crowd_scenarios` at 228eba0 (403 lines) and c6bed17 (442 lines) from the raw GitHub URLs
  and read both (they only read the map and write the JSONs and the suite). The diff is the `scatter` layout, the centre preference
  for routes and the `worlds/<map>/map/map.yaml` lookup. Installed them as `/root/il_data/tools/il_crowd_scenarios_228eba0`
  and `..._c6bed17` (root:root, +x). md5 `98fad4bcf53f8a41e827d223341dd7be` and `464b40f33ed967c419cf1d06221d6a75`.
- A2: ran a dry run first. **On silverbolt the tool's folder search (`find_dir(..., "CS1_reopening.json")`) picks
  `worlds/map_empty/scenarios`, not `worlds/gru_learn/scenarios` where jazz's files are**, because os.walk visits folders in a different order here.
  So I added `--scenarios-dir .../worlds/gru_learn/scenarios --suites-dir .../arena_bringup/configs/benchmark/suites`
  to both commands (same location as jazz; all other arguments exactly as in the task). Both runs exited with rc=0, and nothing existed before.
- The v1 table **matches jazz's exactly** (stage, placed, len): 050p cross 50 13.5, oncoming 50 15.0, cluster 50 14.6,
  mixed 50 12.7; 075p all 75 with the same lengths; 100p cluster 83, oncoming 99, cross 100, mixed 100; 150p cluster 126, oncoming 135,
  cross 150, mixed 150. There were 4 placement warnings, the same as jazz's.
- v2: 8 stages (050/075/100/150 × scatter_0 13.5 m, scatter_1 15.0 m), and all placed counts are full. Every pedestrian has 6 waypoints and
  waypoint_mode 1. Both suites load (16 and 8 stages, map gru_learn, timeout 180, 1 episode each).
- A3: `Pedsim.VMAX = lp("VMAX", 0.25)` (constants.py:214). simulation-setup fc62229 has one local edit,
  `projection_operator: false`. The model checksum is **5f37989ee5** (same method as parity_check.sh).
- B1 video: started `Xvfb :95 -screen 0 1400x1050x24`. A copy of `record_view.sh` in `second` mode
  (`/root/il_data/tools/t014_record_view.sh`) runs the extra RViz with `IL_SOFTWARE_GL=1`, which gives mesa and LIBGL_ALWAYS_SOFTWARE,
  and records :95 with ffmpeg x11grab, 20 fps, CRF 20. My only change is that it keeps recording while il_eval_model is still alive.
  The eval's own RViz on :94 crashed as expected (no rviz process), which is why its `screen.mp4` is unusable. **Frame check
  after 60 s: not black.** RViz drew the crowd, the robot and the gaps at 31 fps.
- B2: driver `/root/il_data/tools/t014_run_both.sh`, run detached: v1 then v2, one at a time, with `IL_DRIVE_REMOTE` unset
  (it is not set on this PC anyway):
  `il_eval_model --model hg_iwr_r14=/root/il_data/models/aditya_ewan_hg_iwr_r14_seed0 --suite il_crowd_<v>.yaml --out /root/il_data/iwr_crowd_<v>`
  (learned scorer and `record_il:=true`, so the session and metrics.csv exist). v1 ran 13:27:25–14:24:14 and v2 ran 14:30:50–15:00:57 CST.
  Both ended with `status: timeout` (il_eval_model's wall-clock limit), `planner_lost: false`, and no planner stalls.
- B3/B4: scored with `/root/il_data/tools/t014_post.py`, which also made the labelled mp4s, stills and highlights. Uploaded the two mp4s to OneDrive.
- B5: nothing is left running (no roslaunch, rosmaster, rviz, Xvfb or ffmpeg; campaign status "nothing running").

## Results
md5 of the generated files (for comparison with jazz):
```
99b91c90aab1405dc899e8828a969bfb  il_crowd_v1.yaml
d365d31a4b9da29cd669cba3c2d44667  il_crowd_v2.yaml
bcad417d41993e6addf9beb8102f12f4  il_crowd_v1_050p_cluster_0.json
429409763a7d39c001169f7a986d1a9d  il_crowd_v1_050p_cross_0.json
9d4a888d34bcc15b564b2389aa07faf5  il_crowd_v1_050p_mixed_0.json
5ec4ba51da9adf433270137dd4755dc9  il_crowd_v1_050p_oncoming_0.json
ef155790c4e45f52f1e43ddfb21dedcb  il_crowd_v1_075p_cluster_0.json
0934b4ddce4550882f0c201701df1e4c  il_crowd_v1_075p_cross_0.json
bfb9d7914df876a0703678a54dffcf82  il_crowd_v1_075p_mixed_0.json
fb2b601a9e77624541a8a9714eaafde5  il_crowd_v1_075p_oncoming_0.json
39e93a887ed829c2f6db442ca2ee0788  il_crowd_v1_100p_cluster_0.json
8ef0a88e5cb98437d70654f61d4de2fa  il_crowd_v1_100p_cross_0.json
c83dc2bbe42754501f7cc0bc1beefb3b  il_crowd_v1_100p_mixed_0.json
dfb4f515a8b55bb0df8c186845770da0  il_crowd_v1_100p_oncoming_0.json
d176505d77dd935fce8a283b84dc5d7d  il_crowd_v1_150p_cluster_0.json
d88e27415258b2816ed77bd2234c65bb  il_crowd_v1_150p_cross_0.json
89135d3adf05697eb49cf62a1a48c27d  il_crowd_v1_150p_mixed_0.json
677c8e0d379df05df1d9f6242ac7b72e  il_crowd_v1_150p_oncoming_0.json
372dd2d64b9c4a5b2f1b9c7730592615  il_crowd_v2_050p_scatter_0.json
be6d6217febdbc7b605200ddc97e9968  il_crowd_v2_050p_scatter_1.json
308ef4ee9efb175543bbff0739f21afd  il_crowd_v2_075p_scatter_0.json
a24aa325094b2632fcda41ef4b341d01  il_crowd_v2_075p_scatter_1.json
bc1fcc48fab7df512c3d89fc2ee58085  il_crowd_v2_100p_scatter_0.json
900f6b60dd549e4bf05cc663de01d37b  il_crowd_v2_100p_scatter_1.json
fb3432325b679e1c9419abfddfe1715d  il_crowd_v2_150p_scatter_0.json
34712f5cb93ea4016f90d9dc0267c343  il_crowd_v2_150p_scatter_1.json
```

**il_crowd_v1, HG-IWR r14** (il_eval metrics.csv; contacts are il_eval's planner STATUS_COLLIDING runs; closest is the
robot-to-ped centre distance; collision-free means goal and 0 contacts):

| # | stage | peds (placed) | outcome | time to goal s | contacts | contact time s | closest ped m | collision-free |
|---|---|---|---|---|---|---|---|---|
| 0 | 050p_cross_0 | 50 (50) | timeout | - | 29 | 31.9 | 0.03 | no |
| 1 | 050p_oncoming_0 | 50 (50) | goal | 89.0 | 28 | 36.0 | 0.15 | no |
| 2 | 050p_cluster_0 | 50 (50) | goal | 99.5 | 16 | 19.6 | 0.19 | no |
| 3 | 050p_mixed_0 | 50 (50) | goal | 65.0 | 15 | 27.8 | 0.02 | no |
| 4 | 075p_cross_0 | 75 (75) | timeout | - | 44 | 40.5 | 0.02 | no |
| 5 | 075p_oncoming_0 | 75 (75) | goal | 63.0 | 13 | 11.5 | 0.03 | no |
| 6 | 075p_cluster_0 | 75 (75) | goal | 92.0 | 41 | 37.1 | 0.01 | no |
| 7 | 075p_mixed_0 | 75 (75) | timeout | - | 80 | 78.9 | 0.01 | no |
| 8 | 100p_cluster_0 | 100 (83) | timeout* | - | 103 | 92.3 | 0.01 | no |
| 9–15 | 100p oncoming/cross/mixed, 150p all four | | **not run** (il_eval_model time limit) | | | | | |

\*ep 8 ran 179.3 of 180 s of sim time before il_eval_model stopped the run, so this is effectively a real timeout.

| peds | stages run | collision-free | goal reached | contacts (sum) |
|---|---|---|---|---|
| 50 | 4/4 | 0/4 | 3/4 | 88 |
| 75 | 4/4 | 0/4 | 2/4 | 178 |
| 100 | 1/4 | 0/4 | 0/4 | 103 |
| 150 | 0/4 | 0/4 | 0/4 | - |
| all | 9/16 | **0/16** | 5/16 | 369 |

**il_crowd_v2, HG-IWR r14:**

| # | stage | peds | outcome | time to goal s | contacts | contact time s | closest ped m | collision-free |
|---|---|---|---|---|---|---|---|---|
| 0 | 050p_scatter_0 | 50 | goal | 44.5 | 1 | 0.1 | 0.53 | no |
| 1 | 050p_scatter_1 | 50 | goal | 34.5 | 2 | 2.7 | 0.24 | no |
| 2 | 075p_scatter_0 | 75 | goal | 28.5 | 2 | 2.9 | 0.37 | no |
| 3 | 075p_scatter_1 | 75 | goal | 44.5 | 9 | 6.3 | 0.14 | no |
| 4 | 100p_scatter_0 | 100 | goal | 53.0 | 8 | 5.8 | 0.03 | no |
| 5 | 100p_scatter_1 | 100 | goal | 57.5 | 13 | 6.4 | 0.10 | no |
| 6 | 150p_scatter_0 | 150 | goal | 41.0 | 22 | 6.4 | 0.05 | no |
| 7 | 150p_scatter_1 | 150 | **cut off** after 25.7 s sim (result logged as ABORTED) | - | 20 | 5.5 | 0.04 | no |

| peds | collision-free | goal reached | contacts (sum) |
|---|---|---|---|
| 50 | 0/2 | 2/2 | 3 |
| 75 | 0/2 | 2/2 | 11 |
| 100 | 0/2 | 2/2 | 21 |
| 150 | 0/2 | 1/2 (2nd cut off) | 42 |
| all | **0/8** | 7/8 | 77 |

Sim speed (sim s per wall s, per stage, from episodes.csv): v1 50p 0.48–0.57, 75p 0.28–0.29, 100p about 0.23;
v2 50p 0.60, 75p 0.31, 100p 0.18, 150p **0.08** (150p_scatter_0: 41 s of sim time took 490 s). The host was not CPU-bound
(96 cores, about 9% used). The single-threaded sim (flatland, pedsim, mbf) is the bottleneck.

Video: the check passed, and the full runs are recorded.
- `~/il_share/iwr_crowd_v1/iwr_crowd_v1.mp4`: 261 MB, 1280x960, 63 min, CRF 26, with a stage/peds/result label on each episode.
- `~/il_share/iwr_crowd_v2/iwr_crowd_v2.mp4`: 159 MB, 1280x960, 36 min.
- `ops/silverbolt/crowd_v1_iwr_stills/`: 9 stills (960 px JPEG, mid-episode) and `highlight.mp4` (ep 8 100p_cluster,
  the most contacts, at its first contact; 25 s, 720 px, 0.62 MB).
- `ops/silverbolt/crowd_v2_iwr_stills/`: 8 stills and `highlight.mp4` (ep 6 150p_scatter_0, 22 contacts; 25 s, 720 px, 0.78 MB).
- Raw data: `/root/il_data/iwr_crowd_<v>/` (hg_iwr_r14/{metrics.csv, run.yaml, sessions/, videos/}, video/screen.mkv,
  score.md, score.json). v1 is 2.0 GB and v2 is 1.8 GB.

OneDrive (`rclone ls`, video only):
```
gtonedrive:il_crowd_v1_iwr_2026-12-18/  261169838 iwr_crowd_v1.mp4
gtonedrive:il_crowd_v2_iwr_2026-12-18/  158980653 iwr_crowd_v2.mp4
```

## Problems / needs
- **Unfinished stages:** il_eval_model's timeout assumes the sim runs at real time
  (`sum(episodes*(timeout+20))+180` wall s). At 0.08–0.3× real time it stopped v1 after 9/16 stages and v2 in its last stage.
  To get the rest:
  (a) a sub-suite of the missing stages (v1 100p oncoming/cross/mixed + 4×150p, v2 150p_scatter_1), run the same way.
  At about 0.1× real time a 180 s timeout can take up to about 30 min of wall time per stage, so il_eval_model will cut those again unless
  (b) its timeout is scaled for slow sims (e.g. a `--wall-factor` option, or reading the timeout from /clock instead).
  I did not change il_eval_model (that is code). A human needs to decide which option.
- The scenario tool at both commits writes to `worlds/map_empty/scenarios` on silverbolt unless `--scenarios-dir` is given,
  because of os.walk order. Suggested fix: derive the scenarios folder from the map (`worlds/<map>/scenarios`).
- The contact numbers are il_eval's planner STATUS_COLLIDING runs, not score_positions.py's 0.55 m centre distance.
  In all 9 v1 episodes colliding_ticks equals hold_still_ticks; in v2 that holds for 2 of 8. Example: v2 050p_scatter_0 has 1 contact with the closest ped at 0.53 m. So these are
  not directly comparable with jazz's DynamicGap tables. score_positions.py was not part of this task and I did not run it. The sessions are kept.
- The highlight shows the first contact of the episode with the most contacts, which may not be its worst moment.
- Housekeeping: the snap rclone could not read root-owned files in the share ("permission denied"), so I chowned
  `/root/share/iwr_crowd_v1` and `iwr_crowd_v2` to uid 1000. The scripts I used are in `/root/il_data/tools/t014_*`.
  No code repos were changed; the only new files there are the 24 scenario JSONs and 2 suite YAMLs.
