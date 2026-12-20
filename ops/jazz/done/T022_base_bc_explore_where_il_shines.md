# T022: base_bc across our scenario suites, to find where imitation learning does well
Status: done
When: 2026-12-19 18:39–19:35 EST on jazz (container clock is 1 h behind: 17:43–18:19 for the runs)

## Done
- Checks before starting:
  - Nothing was running (campaign status said "nothing running", and there was no roslaunch, il_eval, Xvfb, ffmpeg or rviz).
  - `Pedsim.VMAX = 0.25` (constants.py:214).
  - `projection_operator: false` (simulation-setup `configs/mbf/local/dgap_local_planner_params.yaml:12`).
  - The model checksum is **36c34f14b1**, computed with the `ops/parity_check.sh` method, and matches.
- ≤75-ped filter: I added two sub-suites to `arena_bringup/configs/benchmark/suites/`. Their stage blocks are copied text-for-text from the originals and were checked equal after parsing.
  - `il_crowd_v1_le75.yaml` = v1 stages 0–7 (50p and 75p cross/oncoming/cluster/mixed).
  - `il_crowd_v2_le75.yaml` = v2 stages 0–3 (50p and 75p scatter_0/1).
  - il_kept_v2 (35–50 peds) and il_dgap_fail_v2 (50 peds) ran as they are. The ped counts come from the scenario JSONs.
- One driver ran the 4 suites in order: `ops/jazz/il_explore_base_bc/run_all.sh` (in the container at `/root/il_data/base_bc_explore/`).
  - Each suite had its own Xvfb :95 and the T019 `record_view.sh` in MODE `own`.
  - Each suite used one launch, the same way il_eval_model passes the model, with no wall limit:
    `DISPLAY=:95 IL_SOFTWARE_GL=1 LIBGL_ALWAYS_SOFTWARE=1 roslaunch arena_bringup start_trials.launch learned_gap_scorer:=true learned_gap_scorer_path:=/root/il_data/models/aditya_ewan_r0_retrain_seed2/gap_scorer.json tm_modules:=benchmark benchmark_suite:=<suite> ped_vmax:=0.25 record_il:=true il_data_root:=/root/il_data/base_bc_explore/<suite> il_operator:=model_base_bc`
  - I confirmed that the benchmark_resume relaunch carries `learned_gap_scorer:=true`, the model path, `ped_vmax:=0.25` and the data root. The rosparams `/learned_gap_scorer` = true and `/ped_vmax` = 0.25.
  - Wall time per suite: crowd_v1 851 s, crowd_v2 361 s, kept_v2 470 s, dgap_fail_v2 about 320 s.
  - **No crashes.** The only "process has died" lines are the normal rosmaster hand-off and shutdown (exit −15).
- Scoring: `score_explore.py` is the T016 scorer, unchanged, plus some extra columns and files:
  - Extra columns: max local crowd (peds within 2.5 m), robot speed (odom twist), and RTF from reset to the next `begin` row, so the last stage has one too.
  - Extra files: a per-sample timeline and a moments CSV.
  - Before using it, I checked it against the T016 scorer on a 42-episode session (dgap_baseline_kept_v2). The core metrics were identical and the contacts CSV was byte-identical.
- Videos: `post.py` made labelled H.264 videos, one per suite. The label shows stage, peds, max local crowd and the result. It also made 6 clips and summary.csv.
  - I uploaded the 4 full videos with `rclone copy` to `gtonedrive:il_where_il_shines_2026-12-19/`. The listing shows all 4 at full size.
- At the end nothing is running. VMAX is still 0.25 and projection_operator is still false.

## Results
Contact = robot–ped centre distance ≤ 0.55 m. CF = goal with 0 contacts. Local crowd = peds within 2.5 m of the robot. Times are sim s.

**Summary per suite** (`summary.csv`)
| suite | stages | goals | CF | CF rate | mean contacts | mean contact s | mean time to goal s | mean max local crowd | RTF |
|---|---|---|---|---|---|---|---|---|---|
| il_crowd_v1 (≤75p) | 8 | 8 | 0 | 0.00 | 4.5 | 8.61 | 37.5 | 16.8 | 0.28–0.55 |
| il_crowd_v2 (≤75p) | 4 | 4 | 2 | 0.50 | 1.5 | 2.33 | 33.6 | 6.0 | 0.31–0.61 |
| il_kept_v2 | 14 | 10 | 6 | 0.43 | 1.07 | 3.71 | 17.6 | 6.1 | 0.59–0.94 |
| il_dgap_fail_v2 | 9 | 8 | 4 | 0.44 | 0.44 | 0.98 | 16.2 | 6.2 | 0.58–0.60 |

**Per stage** (outcome, time s, contacts, contact s, closest ped m, CF, max local crowd, RTF)
- crowd_v1:
  - 050p cross: GOAL, 34.5 s, 3 contacts, 7.42 s, 0.230 m, no, 10, 0.55
  - 050p oncoming: GOAL, 36.5 s, 6, 12.83 s, 0.287 m, no, 21, 0.55
  - 050p cluster: GOAL, 48.5 s, 3, 7.43 s, 0.369 m, no, 18, 0.54
  - 050p mixed: GOAL, 33.5 s, 3, 7.30 s, 0.162 m, no, 12, 0.55
  - 075p cross: GOAL, 50.0 s, 10, 15.93 s, 0.102 m, no, 22, **0.28**
  - 075p oncoming: GOAL, 30.0 s, 2, 8.72 s, 0.098 m, no, 25, **0.29**
  - 075p cluster: GOAL, 36.5 s, 3, 2.86 s, 0.159 m, no, 10, **0.28**
  - 075p mixed: GOAL, 30.5 s, 6, 6.38 s, 0.050 m, no, 16, **0.28**
- crowd_v2:
  - 050p scatter_0: GOAL, 47.0 s, 0 contacts, 0.723 m, **CF**, 3, 0.61
  - 050p scatter_1: GOAL, 22.5 s, 0, 0.914 m, **CF**, 4, 0.61
  - 075p scatter_0: GOAL, 31.0 s, 1, 1.64 s, 0.434 m, no, 6, **0.31**
  - 075p scatter_1: GOAL, 34.0 s, 5, 7.66 s, 0.168 m, no, 11, **0.31**
- kept_v2:
  - The six 35-ped snapshots (27–34) are 2/6 CF (28, 32). Stage 27 timed out (1 contact). Each of 29, 31 and 34 had shallow-to-medium contacts (0.26–0.51 m).
  - Of the 50-ped stages, 09, 12, dgap_fail_04 and dgap_fail_06 are CF in 15–16.5 s. Snapshot 22 reached the goal with 3 contacts.
  - **Snapshots 13, 15 and 20 timed out with deep contacts**: 0.243, **0.010** and **0.036** m, with 10.5 s of contact in 15.
  - RTF is 0.93 for the 35-ped stages (0.76 for 34) and about 0.60 for the 50-ped stages.
- dgap_fail_v2:
  - CF: 00, 02, 04 and 08, in 11.5–14 s.
  - 01, 03, 05 and 06 reached the goal with 1 shallow contact each (0.44–0.52 m).
  - 07 timed out 1.9 m from the goal **without contact**.
  - RTF is 0.58–0.60 throughout.
- The same scenarios appear in both kept_v2 and dgap_fail_v2. dgap_fail_v2_04 was CF both times. dgap_fail_v2_06 was CF in kept_v2 but had 1 contact (0.444 m) in dgap_fail_v2, so single episodes vary.

**Where base_bc does best**
- Its best results are on the **25 s snapshot stages with 35–50 peds and moderate local crowds (5–9 peds within 2.5 m)**:
  - dgap_fail_v2: 8/9 goals and 4/9 CF, with only 4 contacts in total, all shallow (≥ 0.44 m).
  - kept_v2: 6/14 CF. Its 50-ped dgap_fail-derived stages were CF in 2/2.
  - On these stages it reaches the goal fast, in 11.5–17 s, at about 0.7 m/s.
- It also does well on **sparse scatter crowds (crowd_v2 50p): 2/2 CF**. However, the local crowd there never reached 5, so these do not count as "moments".
- It does worst where peds are placed **on the start–goal line (crowd_v1)**. There the local crowd reaches 10–25, and the model reached the goal in all 8 stages but was never collision-free. It had 3–10 contacts per stage, and in the 75-ped stages the contacts were deep (0.05–0.10 m).
  - It does keep moving at 0.65–0.73 m/s through 10–22 peds for several seconds between contacts. That is where most of the "dense pass" moments come from (22 of 47).
- It does not stop or freeze in crowds: every moment has a mean speed of 0.6–0.75 m/s. Its failures are contacts, plus 4 timeouts in snapshot stages (3 of them with deep contacts).

**Moments** (54 in total: 47 dense passes and 7 CF goals with max local crowd ≥ 5). The full list is in `il_explore_base_bc/moments_all.csv`. The per-stage best moments, with video times, are in `il_explore_base_bc/moments_table.md`. Highlights:
| suite | stage | t s | peds ≤2.5 m (max/mean) | speed m/s | closest m | video (suite mp4) | description |
|---|---|---|---|---|---|---|---|
| crowd_v1 | 075p_oncoming_0 | 15.2–30.0 | 22/8.7 | 0.66 | 0.56 | 8:41–9:32 | keeps moving for 14.8 s through the oncoming stream with no contact, then reaches the goal |
| crowd_v1 | 075p_cross_0 | 13.3–19.2 | 22/16.0 | 0.67 | 0.55 | 5:38–5:59 | 5.9 s through the crossing crowd, with 16 peds within 2.5 m on average |
| crowd_v1 | 050p_mixed_0 | 8.3–19.4 | 12/7.5 | 0.66 | 0.56 | 4:03–4:23 | 11.1 s through a mixed crowd with no contact |
| crowd_v1 | 075p_mixed_0 | 8.9–17.5 | 16/10.8 | 0.73 | 0.59 | 12:19–12:50 | 8.6 s through 16 peds with no contact |
| crowd_v1 | 050p_cluster_0 | 18.8–22.2 | 17/11.5 | 0.73 | 0.55 | 2:52–2:58 | squeezes through a 17-ped cluster |
| crowd_v2 | 075p_scatter_1 | 12.8–14.7 | 7/5.8 | 0.65 | 0.56 | 4:24–4:30 | dense pass just before its first contact |
| kept_v2 | snapshots_v2_31 | 4.9–10.7 | 6/5.0 | 0.67 | 0.60 | 1:28–1:35 | 5.8 s past 6 peds with no contact |
| kept_v2 | snapshots_v2_09 | whole episode, 16.5 | 6 | 0.71 | 0.64 | 2:50–3:17 | CF goal |
| kept_v2 | snapshots_v2_12 | whole episode, 15.0 | 6 | 0.72 | 0.56 | 3:18–3:43 | CF goal |
| kept_v2 | dgap_fail_v2_06 | whole episode, 15.5 | 7 | 0.74 | 0.65 | 6:51–7:17 | CF goal (this stage had a contact in the dgap_fail_v2 run) |
| dgap_fail_v2 | dgap_fail_v2_00 / 04 / 08 | whole episode, 14.0 / 12.0 / 13.0 | 6 / 5 / 6 | 0.68–0.74 | 0.79 / 0.63 / 0.68 | 0:06 / 2:11 / 4:18 | CF goals |
| dgap_fail_v2 | dgap_fail_v2_01 | 0.4–7.1 | 8/6.1 | 0.70 | 0.92 | 0:31–0:43 | 6.7 s through 8 peds, closest 0.92 m |
| dgap_fail_v2 | dgap_fail_v2_06 | 7.2–9.9 | 9/7.3 | 0.71 | 0.59 | 3:08–3:13 | passes 9 peds with no contact |

- Many dense passes end exactly where a contact starts, which shows up as a closest distance of 0.55–0.56 m. In crowd_v1 they are stretches between contacts, not whole clean episodes.

**Clips** (`ops/jazz/il_explore_base_bc/clips/`, 720x540, 4.9–15 s, 0.24–0.62 MB each)
- The clips are sped up to sim real time; the factor is in the label. The source times are listed in `clips/clips.json`.
- The clips are:
  - `moment1_il_crowd_v1_075p_oncoming_0.mp4`
  - `moment2_il_crowd_v2_075p_scatter_1.mp4`
  - `moment3_il_snapshots_v2_15.mp4`
  - `moment4_il_dgap_fail_v2_06.mp4`
  - `moment5_il_crowd_v1_075p_cross_0.mp4`
  - `moment6_il_crowd_v1_050p_cluster_0.mp4`
- They were picked as the best dense pass in each suite, then the next best by peds nearby. Note that moment3 (snapshots_v2_15) is in an episode that later timed out with a deep contact.

**Sim speed (RTF = sim s / wall s)**
- **Below 0.5: all 75-ped stages.** crowd_v1 075p is 0.28–0.29 (4 stages) and crowd_v2 075p is 0.31 (2 stages).
- 50-ped stages: 0.54–0.61. 35-ped snapshots: 0.76–0.94.

**Files**
- `ops/jazz/il_explore_base_bc/`:
  - `<suite>_{metrics,contacts,moments}.csv`, `summary.csv`, `moments_all.csv`, `moments_table.md`, `clips/`
  - The scripts: `run_all.sh`, `score_explore.py`, `post.py`
- Full videos:
  - `~/aditya_il_share/il_explore_base_bc/base_bc_<suite>.mp4`: 67 / 29 / 38 / 26 MB, 1280x960, CRF 26
  - Also on OneDrive in `il_where_il_shines_2026-12-19/`, under the same names
- Raw data, 1.1 GB: `/root/il_data/base_bc_explore/<suite>/`
  - sessions: `il_gap_selection/dgap_26-12-19_*`
  - recordings: `video/screen.mkv`
  - timelines: `metrics_timeline.csv`
  - launch logs: `../<suite>_launch.log`

## Problems / needs
- No errors and no crashes.
- **The 75-ped stages are below the 0.5 RTF limit** (0.28–0.31), the same as with DynamicGap in T019/T020b. If "not laggy" has to hold strictly, the crowd suites should be capped at 50 peds. Every 50-ped stage and every snapshot stage was ≥ 0.54.
- I added 2 sub-suite YAMLs, which are untracked in arena-rosnav: `il_crowd_v1_le75.yaml` and `il_crowd_v2_le75.yaml`. I made no other changes to the container repos.
- I moved the first set of clips, whose labels ran off the frame, to `il_explore_base_bc/_discarded/clips_label_overflow/` (2.3 MB) and did not delete them. You may want to leave them out of git.
- Results are 1 episode per stage, so the CF rates are noisy. The dgap_fail_v2_06 scenario was CF in one run and had a contact in the other.
