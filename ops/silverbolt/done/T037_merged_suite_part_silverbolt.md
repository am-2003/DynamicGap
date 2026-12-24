# T037: the 15 non-T046 stages of the merged suite, DynamicGap test pass (3 episodes each)
Status: done. All 45 episodes are complete, scored, clipped and uploaded.
- **11 of the 45 episodes had a contact (24%), with 39 contacts in all.** 30 of the 39 contacts come from Dean's v7 stage.
- move_base_flex crashed once, in episode 35. The watchdog stopped the run, and I ran the remaining 10 episodes as a second run into a new folder. The crashed episode is excluded.

When: 2026-12-24 17:54–18:52 EST on silverbolt. Run 1 was 17:56–18:21 and the remainder run 18:30–18:42.

## Done
1. **Nothing was running before the start:** the campaign was idle, and there was no roslaunch, rosmaster, Xvfb, rviz or ffmpeg. Only the old stray `move_base_legacy_relay.py` (pid 1663454) was there.
2. **Suite** `ops/silverbolt/t037/amended_v6v11_canon_1224_part_silverbolt.yaml` (md5 `d51f9c81…`): 15 stages × 3 episodes, with the order and timeouts as the task says and peds ascending within each group.
   - It matches jazz's uploaded `..._part_silverbolt.yaml` stage for stage (episodes, timeouts, files, map).
   - The only difference is the stage name for Dean's scenario: mine is `dean_clusters_v7_nogroups`, jazz's is `dean_clusters_6x4_tight_sp0.65_v7_nogroups`.
3. **Installed with `cp -n`; nothing was overwritten.**
   - New scenario files: the 6 T045 drafts (from `ops/jazz/t045/scenarios/`) and 3 v5 jsons (from `gtonedrive:best_case_MGS_scenarios_1221_v5/scenarios/`).
   - The suite and the rest suite went into `arena_bringup/configs/benchmark/suites/`.
   - The other 6 scenario files were already installed (T032/T035/T036).
   - **All 15 md5s equal the sources and jazz's `amended_v6v11_canon_1224_scenarios.md5`.**
4. **Setup is the same as T032/T035/T036.** Each script is a copy of T036's with only the paths changed (diffs checked).
   - Checked values: global costmap `1a4b11d6…`, `ped_agent.cpp` `24803225…`, model `ba43bd2e…`, `VMAX = lp("VMAX", 0.25)`, launch `start_trials_t041_shadow.launch` `dc023a0e…`.
   - dynamic_gap is on `shadow_labels_local` at 79e2f2c.
   - Live params in both runs: `/force_factor` 0.0, `/ped_vmax` 0.25, shadow true, `learned_gap_scorer` false, `projection_operator` false, global `obstacle_layer` false, `static_map` true.
   - `/rto/model_score_labels` ran at 10 Hz.
   - `costmap_ped_check`: 0/50 peds on lethal cells in 3 samples (and 0/35 in the rest run).
   - Recording stills `t037/recording_check.jpg` and `recording_check_rest.jpg` show the labels and the purple plan.
5. **Run 1** (`/root/il_data/t037_merged_silverbolt_rec`) completed episodes 0–34.
   - In episode 35 (the 3rd episode of `il_crowd_v5b_035p_route_scatter_0`), mbf died at sim 981.5, 14.2 s into the episode: `[rto/move_base_flex-5] process has died [... exit code -11 ...]`.
   - The launch log also has `terminate called after throwing an instance of 'std::runtime_error' / what(): Duration is out of 64-bit integer range`. Its position in the interleaved log does not show whether it came from mbf.
   - The watchdog stopped the run at 18:21:25.
   - Episode 35 scored as CUT_OFF with 4 contacts. All of them come after the crash (the first at 15.7 s), so they are artifacts of the dead planner. **I excluded it.** Its clip is in `out/clips/_discarded/`.
6. **Rest run** (`/root/il_data/t037_merged_silverbolt_rec_rest`, suite `..._part_silverbolt_rest.yaml`, md5 `5c42d3f8…`): 1 episode of `route_scatter_0`, then 3 each of stages 13–15.
   - All 10 episodes were GOAL. The watchdog logged "run ended normally", and the only "has died" lines are the normal rosmaster SIGTERMs.
   - I re-ran rather than stopping, following T040/T044. It is a fresh folder and nothing was overwritten.
7. **Scoring, clips and upload.**
   - Scored with `score_t038.py`, run `silverbolt_merged_canon`, for both runs. `t037/t037_combine.py` merges the two runs into `t037/results/summary_t037.md` and `episodes_t037_combined.csv`.
   - Clips come from `make_clips_t037.py`, which is `make_clips_t036.py` with only the banner and file names changed: 11 contact clips in `t037/clips/`. Frame check: `t037/clip_frame_check.jpg`.
   - There are two full labelled videos, run1 (166 MB) and rest (82 MB).
   - `clips_run1.csv` still lists the discarded episode-35 clip.
   - Uploaded with `rclone copy` to `gtonedrive:amended_v6v11_1224/merged/silverbolt/` (suite/, md5_list_t037.txt, results/, clips/, full/). `check --size-only --one-way`: **24 matching, 0 differences**.

## Results
Contact means a ped centre ≤ 0.55 m from the robot. Min distance is over the 3 episodes.

| # | stage | contact eps /3 | contacts | min dist m | GOAL / TIMEOUT |
|---|---|---|---|---|---|
| 1 | col_singlecross_bc5_1 | 0/3 | 0 | 0.65 | 3 / 0 |
| 2 | col_headon_v6_1 | **3/3** | 3 | 0.46 | 3 / 0 |
| 3 | col_samedir_v11_1 | 1/3 | 2 | 0.40 | 1 / 2 |
| 4 | col_stopped_v11_1 | 0/3 | 0 | 0.71 | 1 / 2 |
| 5 | col_crowdcross_v11_2 | 0/3 | 0 | 0.56 | 2 / 1 |
| 6 | col_singlecross_v6_2 | 1/3 | 1 | 0.45 | 3 / 0 |
| 7 | dean v7 nogroups | **3/3** | 30 | 0.01 | 2 / 1 |
| 8 | canon_summer_2500_trapped | 0/3 | 0 | 0.59 | 1 / 2 |
| 9 | canon_summer_2658_dense | 0/3 | 0 | 0.65 | 2 / 1 |
| 10 | canon_summer_3533_dead_end | 0/3 | 0 | 0.63 | 0 / 3 |
| 11 | il_crowd_v5a_035p_mixed_edge_1 | 0/3 | 0 | 0.86 | 3 / 0 |
| 12 | il_crowd_v5b_035p_route_scatter_0 | 0/3 | 0 | 0.61 | 3 / 0 |
| 13 | il_crowd_v5b_035p_route_scatter_1 | 1/3 | 1 | 0.51 | 3 / 0 |
| 14 | il_crowd_v1_050p_mixed_0_lite_fg3 | 1/3 | 1 | 0.52 | 3 / 0 |
| 15 | il_eval_v11_50ped_bottom_left_fg3 | 1/3 | 1 | 0.42 | 3 / 0 |
| | **total** | **11/45 = 24%** | **39** | | 33 / 12 |

- **Without Dean's stage the rate is 8/42 (19%).**
  - The T045 drafts give 5/18.
  - The summer canonical stages give 0/9, as in T035.
  - The best_case v5 stages give 3/15, against 6/25 in T032/T043 on the same stages.
- **The repeats of T045 are close:**
  - head-on v6 again has 3/3 contacts at 5.7–6.0 s, with agent5 at 0.46 m.
  - The other drafts reproduced less often here than on jazz: samedir 1/3 (2/3 in T045), stopped 0/3 (2/3), crowdcross 0/3 (1/3), singlecross_v6_2 1/3 (1/3), bc5_1 0/3 (1/3).
- **RTF:**
  - 0.58–0.61 for the 50-ped stages
  - 0.92–0.97 for the 35-ped stages
  - 0.76 for Dean's stage (41 peds)
- **md5 list** (also in `t037/md5_list_t037.txt` and uploaded):
  - col_singlecross_bc5_1 `428668d442bbfc2642456a27fc0ee3fa`
  - col_headon_v6_1 `90a2932bc2661ba731b451d169733f45`
  - col_samedir_v11_1 `8696e3d3ddc79ae750530f95ed8fee5b`
  - col_stopped_v11_1 `cde63db6bccde88970880a5be84b5086`
  - col_crowdcross_v11_2 `85586cf0853e630a26e4f04847ecf6ad`
  - col_singlecross_v6_2 `6520ee4e10b91ca2da6b83fee3c42e5f`
  - dean_clusters_6x4_tight_sp0.65_v7_nogroups `a0b0a7125a3936cc164c6700b226d4e1`
  - canon_summer_2500_trapped `8e82cf080a64a46200d223e69cd5a95c`
  - canon_summer_2658_dense `340ad209f2e2e24ebf59f7a5f90a2ce6`
  - canon_summer_3533_dead_end `b8416a8f422040857c29a85f298cc67d`
  - il_crowd_v5a_035p_mixed_edge_1 `9cd81350428d661bb76790c07763e237`
  - il_crowd_v5b_035p_route_scatter_0 `b4ffe3ea1ff2f69197151c1d1d477124`
  - il_crowd_v5b_035p_route_scatter_1 `8fe364866e1ded974d315a97ba5ce760`
  - il_crowd_v1_050p_mixed_0_lite_fg3 `02b57b7f7f4459949629e89323200cef`
  - 0_50ped_middle_start_v11_fg3 `b110b536374246b35c7892888f2555f7`
  - suite `d51f9c8110e4c94c8042e70b87f1e191`
  - rest suite `5c42d3f8c77f32b6b1c3acd794bc1653`

## Problems / needs
- **mbf crashed once (exit -11), the known segfault.** It cost 1 episode and a 10-episode re-run. In the rest run, the 3rd episode of `route_scatter_0` is labelled "episode 0" in its banner and CSV; the combined CSV numbers it as stage_ep 2.
- **Left in the container** (new untracked files only; nothing existing was changed):
  - 9 scenario jsons
  - 2 suite yamls
  - data in `/root/il_data/t037_merged_silverbolt_rec{,_rest}/`
- **Staging copies** a human can move to `_discarded` or remove:
  - `~/t037_upload/` (249 MB, duplicates OneDrive)
  - `~/t037_dl/`
  - `~/il_share/t037/out/` (root-owned)
- Nothing from this task is still running; I stopped my Xvfb :95.
- `Pedsim.VMAX` is still 0.25, and I found no other ped-speed edits.
