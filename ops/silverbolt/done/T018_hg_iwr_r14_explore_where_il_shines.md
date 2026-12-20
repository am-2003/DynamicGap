# T018: hg_iwr_r14 across our scenario suites: where imitation learning does well (no DynamicGap comparison)
Status: done
When: 2026-12-19 18:40–19:35 EST on silverbolt. The container clock is CST: the runs were 17:47–18:22 CST.

## Done
- **Pre-checks.** Nothing was running: campaign status said "nothing running", and pgrep found no roslaunch, il_eval or rosmaster.
  `Pedsim.VMAX = lp("VMAX", 0.25)` is at constants.py:214, and `projection_operator: false` is set in dgap_local_planner_params.yaml.
  The model checksum is **5f37989ee5** (computed the same way as parity_check.sh). I checked all three again at the end and they were unchanged.
- **The suites were not on silverbolt.** il_kept_v2, il_dgap_fail_v2 and il_snapshots_v2 did not exist anywhere in the container. I installed
  jazz's exported copies from `ops/jazz/export_kept_v2/`: 3 suite yamls go to `arena_bringup/configs/benchmark/suites/` and 49 scenario JSONs go to
  `simulation-setup/worlds/gru_learn/scenarios/`. These are new untracked files and nothing was overwritten. The md5s of all 52 files match the export.
  The suite md5s are il_kept_v2 a2ff4f41…, il_dgap_fail_v2 72388c21… and il_snapshots_v2 3733d51f…. Every stage has 35 or 50 peds, so all of them are ≤ 75.
- **Run.** The driver is `/root/il_data/tools/t018_run.py` (a copy is in `il_explore_hg_iwr_r14/tools/`). It runs one suite at a time, in task order, detached.
  The launch is il_eval_model's own launch, with no wall-clock limit:
  `roslaunch arena_bringup start_trials.launch learned_gap_scorer:=true learned_gap_scorer_path:=…/aditya_ewan_hg_iwr_r14_seed0/gap_scorer.json tm_modules:=benchmark benchmark_suite:=<suite>.yaml record_il:=true il_data_root:=/root/il_data/hg_iwr_r14_explore/<suite>/sessions il_operator:=model_hg_iwr_r14 ped_vmax:=0.25`.
  - **Attempt 1 failed in the first seconds.** I had launched with no DISPLAY, and `pedsim_simulator` (a REQUIRED node) aborted with
    `qt.qpa.xcb: could not connect to display` (exit -6), which shut the launch down. il_eval_model always gives the launch its own Xvfb.
    I stopped my driver and moved the data into `/root/il_data/hg_iwr_r14_explore/_discarded/attempt1_il_kept_v2_no_display`.
    For attempt 2 the launch gets its own Xvfb :94.
  - **Video** as in T014: Xvfb :95, a second RViz with software GL, and ffmpeg x11grab at 20 fps. I checked a live frame after about 90 s and it is not black:
    RViz draws the robot, peds and gaps at 31 fps.
  - **All 3 suites completed** with the benchmark's "COMPLETED", and planner_lost was false each time. Wall times: il_kept_v2 8.0 min,
    il_dgap_fail_v2 5.6 min, il_snapshots_v2 20.3 min. The only "process has died" lines are the launch's own RViz on :94 (software GL, the same as in T014) and
    rosmaster SIGTERM at the benchmark relaunch and at the stop. There were no planner crashes.
- **il_crowd_v1** was not rerun. I rescored T014's session for stages 0–7 only (the stages with 50 and 75 peds).
- **Scoring.** The scorer is `t018_score.py`: the T016 scorer with the same rules (0.55 m centre distance, contacts > 0.5 s apart, GOAL when within 1.1 m), producing the same metrics and per-contact CSV.
  It adds `max_local_crowd` (the most peds within 2.5 m of the robot centre), `time_to_goal_s`, and the robot speed (odom displacement over ±0.25 s).
  RTF is computed per episode as reset(k) → begin(k+1) in episodes.csv, so the last episode has one too.
  Moments, summaries and the labelled mp4s come from `t018_post.py`, and the clips from `t018_clips.py`.
- **Moment detection.** A dense-crowd pass means ≥ 5 peds within 2.5 m, speed > 0.2 m/s and closest > 0.55 m, held for ≥ 2.0 sim s. Dips of up to 0.5 s are bridged,
  and any contact ends the pass. A cf_goal_dense moment is a collision-free goal on a stage whose max local crowd is ≥ 5.
- **Uploads.** I uploaded the 4 labelled videos with `rclone copy` (video only). Nothing is left running, and campaign status says "nothing running".

## Results
### Per suite (1 episode per stage; contacts use the 0.55 m rule; time to goal is the mean over goal episodes)
| suite | stages | goal | collision-free | contacts mean (sum) | contact s mean | time to goal s | closest median m | max local crowd mean | rtf |
|---|---|---|---|---|---|---|---|---|---|
| il_kept_v2 | 14 | 10 | **4 (29%)** | 1.43 (20) | 2.59 | 19.4 | 0.45 | 6.3 | 0.58–0.90 |
| il_dgap_fail_v2 | 9 | 8 | **2 (22%)** | 1.00 (9) | 1.43 | 18.5 | 0.50 | 6.7 | 0.59–0.60 |
| il_snapshots_v2 | 40 | 35 | **20 (50%)** | 0.75 (30) | 1.72 | 16.6 | 0.59 | 5.5 | 0.57–0.90 |
| il_crowd_v1 0–7 (rescore of T014) | 8 | 5 | **0 (0%)** | 17.5 (140) | 41.2 | 81.7 | 0.01 | 24.5 | 0.28–0.57 |

### By stage type (all runs pooled; il_kept_v2 repeats stages of the other two suites)
| stage type | eps | goal | cf | cf rate | contacts mean | closest median m | max local crowd mean |
|---|---|---|---|---|---|---|---|
| 0_50ped_middle_start_v2 | 6 | 5 | 5 | 0.83 | 0.00 | 0.77 | 3.8 (sparse, so no dense moments) |
| **0_50ped_middle_start_v6** | 19 | 19 | 11 | **0.58** | 0.58 | 0.56 | 6.2 |
| smartgap_scenario8 (shelves) | 7 | 6 | 3 | 0.43 | 1.00 | 0.50 | 5.1 |
| 0_50ped_middle_start_v8 | 8 | 8 | 3 | 0.38 | 1.00 | 0.52 | 5.2 |
| 0_50ped_middle_start_v4 | 11 | 7 | 3 | 0.27 | 1.09 | 0.52 | 7.5 |
| smartgap_scenario6 (shelves) | 12 | 8 | **1** | 0.08 | 1.75 | 0.43 | 5.5 |
| il_crowd_v1 50p/75p (all layouts) | 8 | 5 | 0 | 0 | 17.5 | 0.01 | 24.5 |

**Where the model does best:** the open 50-ped "middle_start" snapshots, especially v6 (19/19 goals, 11 collision-free, with ~6 peds near the robot on average).
Sparse v2 snapshots are 5/6 collision-free, but no crowd gets close there.
- On il_dgap_fail_v2_06, a snapshot of a DynamicGap failure, the model was **collision-free in both runs** (kept_v2 and dgap_fail_v2) with **10 peds within 2.5 m**.
  il_snapshots_v2_13 and _20 were also collision-free in both of their runs.
- **Weak spots:** the smartgap_scenario6 shelf corridor (1/12 collision-free, deep contacts down to 0.015 m) and the big il_crowd_v1 crowds
  (0/8 collision-free, 140 contacts, with 19–30 peds within 2.5 m). Across the 63 snapshot-suite episodes the collision-free rate falls as the local crowd grows:
  64% with ≤ 4 peds nearby, 30% with 5–6, 38% with 7–8, and 50% with ≥ 9 (6 eps).
- **Repeat runs of the same scenario (14 stages ran twice).** Collision-free status matched in 13 of 14 pairs. The exception is snapshots_v2_29: 0 contacts in one run,
  3 contacts at 0.069 m in the other. The outcome changed in 2 pairs (snapshots_v2_09 and _34: a timeout in one run, the goal in the other), and the contact count changed in 9.

### Moments where IL shines (147 total: 130 dense-crowd passes and 17 collision-free goals on stages with ≥ 5 peds within 2.5 m; all are in `*_moments.csv`)
Times are sim seconds into the episode. The video timestamp is in seconds into `hg_iwr_r14_<suite>.mp4`.
| # | suite / stage (type) | t s | peds within 2.5 m max (mean) | speed m/s mean (min) | what happens | video s |
|---|---|---|---|---|---|---|
| 1 | kept_v2 ep13 il_dgap_fail_v2_06 (v6) | 0.4–9.6 | 10 (7.0) | 0.63 (0.22) | weaves through a 10-ped cluster with closest 0.69 m and reaches the goal collision-free in 21.5 s **(clip2)** | 415.0–430.7 |
| 2 | dgap_fail_v2 ep6 il_dgap_fail_v2_06 (v6) | 0.5–6.2 | 10 (7.0) | 0.67 (0.27) | same scene again, also collision-free; goal in 23.0 s, closest 0.66 m **(clip6)** | 209.2–218.8 |
| 3 | snapshots_v2 ep11 (v4) | 0.5–7.8 | 9 (6.6) | 0.69 (0.43) | ped ring all around at the start; drives straight through without slowing; collision-free goal in 18.5 s, closest 0.76 m **(clip4)** | 389.9–402.2 |
| 4 | snapshots_v2 ep6 (v4) | 5.4–13.6 | 7 (5.6) | 0.75 (0.73) | crosses a crowd at near-constant 0.75 m/s with closest 1.32 m; collision-free goal in 15.0 s **(clip5)** | 210.8–225.0 |
| 5 | kept_v2 ep10 il_snapshots_v2_20 (v6) | 4.2–9.5 | 7 (5.6) | 0.53 (0.20) | passes through 7 peds with closest 0.73 m; collision-free goal in 20.5 s (also collision-free in the snapshots run) | 316.8–325.8 |
| 6 | snapshots_v2 ep13 (v6) | 1.7–8.4 | 7 (5.9) | 0.59 (0.21) | slows but keeps moving past 7 peds with closest 0.61 m; collision-free goal in 20.5 s (also collision-free in kept_v2) | 459.7–471.1 |
| 7 | dgap_fail_v2 ep5 (v6) | 0.6–4.7 | 7 (6.0) | 0.73 (0.69) | fast exit from a crowd at the start (closest 0.71 m); collision-free goal in 13.0 s | 186.8–193.5 |
| 8 | snapshots_v2 ep38 (smartgap8, shelves) | 3.6–7.1 | 7 (5.6) | 0.74 (0.66) | passes 7 peds between the shelves with closest 0.67 m; collision-free goal in 15.0 s | 1142.7–1147.4 |
| 9 | kept_v2 ep2 il_snapshots_v2_29 (smartgap6) | 7.8–11.3 | 6 (5.0) | 0.60 (0.20) | the only collision-free run on smartgap6: passes 6 peds with closest 1.02 m; goal in 21.0 s | 61.5–65.3 |
| 10 | crowd_v1 ep0 050p_cross | 47.7–63.8 | 12 (8.0) | 0.64 (0.20) | 16 s through a crossing flow with closest 0.81 m, but the episode had 21 contacts and timed out **(clip1)** | 89.1–117.6 |
| 11 | crowd_v1 ep2 050p_cluster | 75.7–85.7 | 15 (9.7) | 0.64 (0.20) | 10 s inside a 15-ped cluster with no contact (closest 0.61 m); the episode reached the goal with 12 contacts **(clip3)** | 620.4–638.3 |
| 12 | crowd_v1 ep7 075p_mixed | 23.4–26.6 | 30 (27.2) | 0.62 | 3 s with 27–30 peds within 2.5 m and no contact. It rides the line (closest 0.55 m), and the episode had 40 contacts | 2054.4 |

- crowd_v1 contributes 90 of the 130 passes, but most of them graze the 0.55 m contact line (closest 0.55–0.56 m) inside episodes with 4–40 contacts.
  They show that the robot keeps moving in a dense crowd, not that it stays clear. **The convincing moments are #1–#9, from the 50-ped snapshot scenes.**
- Clips (`il_explore_hg_iwr_r14/clips/`, each 15 s or less, 720×540, 0.66–0.85 MB) are cut from the labelled mp4, so the labels and the yellow "IL moment" banner are included.
  Only passes with closest ≥ 0.6 m were eligible, ranked by mean crowd × length (×1.5 when the episode was collision-free), at most 2 per suite. The list is in `clips/clips.csv`.

### Sim speed (sim s per wall s, per episode)
- il_kept_v2: 0.58–0.90. il_dgap_fail_v2: 0.59–0.60. il_snapshots_v2: 0.57–0.90. The 35-ped shelf scenes run at 0.73–0.90 and the 50-ped scenes at 0.57–0.60.
  **No new stage was below 0.5.**
- il_crowd_v1 (T014 data): 50p 0.55–0.57. **75p 0.28–0.29: all four 75-ped stages (cross, oncoming, cluster, mixed) are below 0.5 and are flagged as laggy.**
  Each 75-ped stage took 216–629 s of wall time.

### Files
- `ops/silverbolt/il_explore_hg_iwr_r14/`: `<suite>_{metrics,contacts,moments}.csv` and `<suite>_summary.{md,json}` for il_kept_v2, il_dgap_fail_v2,
  il_snapshots_v2 and il_crowd_v1 (each summary.md has the full per-stage table), plus `clips/` (6 mp4s and clips.csv) and `tools/` (run, score, post and clips scripts).
- Container: `/root/il_data/hg_iwr_r14_explore/<suite>/`, with sessions (558 MB), video/screen.mkv, launch.log, metrics_t018*.csv (including `_ts.csv`, the per-sample
  crowd/speed timeseries) and driver.log. il_crowd_v1's rescore is in `.../il_crowd_v1_rescore/`.
- Share `~/il_share/hg_iwr_r14_explore/` and OneDrive (`rclone ls`):
```
gtonedrive:il_where_il_shines_2026-12-19/
 42589383 hg_iwr_r14_il_kept_v2.mp4
 31270859 hg_iwr_r14_il_dgap_fail_v2.mp4
107963705 hg_iwr_r14_il_snapshots_v2.mp4
213698130 hg_iwr_r14_il_crowd_v1.mp4    (T014 screen recording, stages 0-7 only, relabelled with the T016-rule numbers)
```
  (jazz's base_bc_*.mp4 files were already in that folder. I did not touch them, and the names do not overlap.)

## Problems / needs
- **The suites had to be installed.** The task assumed il_kept_v2, il_dgap_fail_v2 and il_snapshots_v2 existed on silverbolt, but they did not.
  I used jazz's T010 export, verified by md5. They are untracked additions in arena-rosnav and simulation-setup; to retire them, move them into a `_discarded/` folder.
- **Rule slip:** while tidying, I ran `rmdir --ignore-fail-on-non-empty` on `il_explore_hg_iwr_r14/_discarded/`. It was an empty folder I had created a minute before,
  and it held nothing, because its only content (the first clip set) had just been moved to `~/il_share/hg_iwr_r14_explore/_discarded/`. No data was lost,
  but rmdir is on the never-use list.
- **First clip set retired.** It ranked clips without a clearance filter and picked two crowd_v1 passes at 0.55–0.56 m. It is kept in
  `~/il_share/hg_iwr_r14_explore/_discarded/clips_v1_closest_any/` and in the container's `_discarded/`.
- The model is **not** good in the big crowds. il_crowd_v1 50p/75p gives 0/8 collision-free and a median closest of 0.01 m, and v1's 75p stages are laggy here (RTF 0.29).
  So where IL looks best is the open 50-ped snapshot scenes, not dense crowds.
- With 1 episode per stage, results are noisy: repeat runs changed the contact count in 9 of 14 pairs, though collision-free status in only 1. To firm up "v6 good, smartgap6 bad",
  run more episodes of v6 and smartgap6, for example ×5 each, which is about 15 min of wall time here.
- "Peds within 2.5 m" counts all peds by centre distance, including any behind shelves.
- The launch's own RViz (on :94, software GL) crashes at start (exit -6), as it did in T014. This is harmless because recording uses the second RViz on :95.
- Seen again: the stray `move_base_legacy_relay.py` (pid 1663454, running since Dec 14) is still in the container. I left it alone.
