# T032: best_case_v5 stages 7-10, DynamicGap, no dyn agents in global planner, recorded with softmax labels
Status: done. All 20 episodes ran (stages 7–10, 20/20 GOAL) and were scored and clipped. The combined 10-stage table is written and everything is uploaded.
When: 2026-12-24 12:45–13:16 EST on silverbolt. The run itself was 12:48–13:09 EST; container times are CST.

## Done
1. **Nothing was running:** campaign idle; no roslaunch, rosmaster, Xvfb, rviz or ffmpeg in the container.
2. **Setup is identical to jazz T043/T044, so nothing was rebuilt.**
   - `ped_agent.cpp` md5 `248032250af5ebd4c1bebdd48984a58a`; `VMAX = lp("VMAX", 0.25)`; `projection_operator: false`.
   - Global costmap md5 `1a4b11d6ecec184e78352b699212bb76`.
   - Model md5 `ba43bd2e3d98e664c9f4b9e8f1e7afab`.
   - dynamic_gap is on `shadow_labels_local` and clean, at 79e2f2c / f6c1553 / 4734b48. These are silverbolt's own local commit ids for the same patches, so they differ from jazz's 434611f / cfb4057.
   - The source md5s are **identical to jazz's**: `Planner.cpp` 9cfb3dc8…, `TrajectoryVisualizer.cpp` 8d117ca5…, `il_score_labels` 766cd3c0…, `arena.rviz` 2c34bc42….
   - `libdynamic_gap.so` was built 09:18:39, after the sources (09:18:08).
3. **Suite and scenarios.**
   - The v5 suite and the 4 scenario jsons were missing here. I downloaded them from `gtonedrive:best_case_MGS_scenarios_1221_v5/` into `~/t032_dl/` and installed them without overwriting; none existed before.
   - Suite md5 `ee91438359068e825a4c98229791bbe4` = jazz T043's `ee914383…`. Jazz gave no md5s for the jsons (T043 only says its copies are identical to OneDrive):

     | json | md5 |
     |---|---|
     | `il_crowd_v1_050p_mixed_0_lite_fg3.json` | `02b57b7f7f4459949629e89323200cef` |
     | `0_50ped_middle_start_v11_fg3.json` | `b110b536374246b35c7892888f2555f7` |
     | `smartgap_scenario11_fg3.json` | `83e834cb45b995c764a726016d3021c9` |
     | `0_50ped_middle_start_v3_fg3.json` | `c04228507c695ade6e194333e995245d` |

   - New suite `best_case_v5_s7to10_nodyn_rec.yaml` (md5 `9ae038db…`, written with noclobber). A yaml parse confirms its stages equal stages 7–10 of v5: 5 episodes each, timeout 110 s. Copy in `t032/`.
4. **Launch: same as jazz.**
   - Silverbolt had no `start_trials_t041_shadow.launch`, so I installed jazz's copy (md5 `dc023a0e…`) as a new file. It is silverbolt's `start_trials.launch` plus only the 3 shadow-param lines.
   - Launched with `benchmark_launch_file:=start_trials_t041_shadow.launch`. I confirmed in `pgrep` that the benchmark relaunch also uses it.
   - Helpers: jazz T043's `labels_keeper.sh` and T044's `t044_watchdog.sh`, with only the data paths changed (diffs checked); record_view.sh in `second` mode on a fresh `Xvfb :95`.
   - Data root `/root/il_data/bestcase_nodyn_rec_s7to10`. Scripts are in `t032/`.
   - `xhost +local:root` on :1 OK.
5. **Checks in the first 3 min: all passed.**
   - Params: shadow true, path = base BC, `learned_gap_scorer` false, `man_gap` false, `/force_factor` 0.0, `/ped_vmax` 0.25, global `obstacle_layer` false, `semantic_layer/observation_sources` '', `global_frame` map, `static_map` true, local `obstacle_layer` true, `projection_operator` false.
   - `costmap_ped_check.py`, 3 samples: 0/20 + 0/15, 0/18 + 0/17, 0/21 + 0/14 peds on lethal global-costmap cells; 29306 lethal cells, constant.
   - `/rto/manual_gap_sample` 10.0 Hz, schema 5, finite model_scores. `/rto/model_score_labels` 10.0 Hz (`* 51% (-0.2)`, `19% (-1.2)`).
   - Recording still `t032/recording_check.jpg` (t = 150 s, luma 185) shows the labels and the purple global plan.
6. **Run:** 20/20 episodes, `video_done` written; the watchdog logged "run ended normally". There was **no mbf death**: the only "has died" lines are the two rosmaster SIGTERMs from the benchmark relaunch and the end of the run. RTF was 0.89 on stage 7 and 0.57–0.59 on stages 8–10.
7. **Scoring, clips and video.**
   - Scored with `score_t038.py` (unchanged), run `silverbolt_bestcase_nodyn`. CSVs are in `bestcase_nodyn/`.
   - Clips and the full video come from `t032/make_clips_t032.py`. That is jazz's `make_clips_t043.py` with only the machine label and file names changed, so the overlay and the yellow "global planner: static map only" line are the same.
   - Clips are in `bestcase_nodyn/clips/`; frame check in `t032/clip_frame_check.jpg`.
   - Full video: `/root/il_data/bestcase_nodyn_rec_s7to10/full/t032_silverbolt_bestcase_nodyn_v5_s7to10_full_labelled.mp4` (144 MB).
8. **Combined table:** `bestcase_nodyn/combined_10stages.md`.
9. **Upload** with `rclone copy` to `gtonedrive:best_case_MGS_scenarios_1221_v5/dg_nodyn_labels/silverbolt/`. `check --size-only --one-way`: **17 matching, 0 differences**. Uploaded:
   - CSVs, the combined table, the suite and the recording still
   - clips and `clips.csv`
   - the full labelled video
   - `raw_s7to10/` (screen.mkv, video_start_wall.txt, episodes.csv)
   - `scripts/`

   **Jazz's held T044 outputs are not reachable from silverbolt, so they were not uploaded.**

## Results
Combined table. Contact = robot-to-ped centre ≤ 0.55 m.

| # | stage | machine | eps | goals | contact eps | contacts | mean time s (all / goal) |
|---|---|---|---|---|---|---|---|
| 1 | il_crowd_v5a_035p_mixed_edge_2 | jazz | 5 | 5 | 0 | 0 | 41.3 / 41.3 |
| 2 | il_crowd_v5a_035p_mixed_edge_0 | jazz | 5 | 5 | 0 | 0 | 40.4 / 40.4 |
| 3 | il_crowd_v5a_035p_mixed_edge_1 | jazz | 5 | 5 | 1 | 1 | 33.8 / 33.8 |
| 4 | il_crowd_v5b_035p_route_scatter_0 | jazz | 5 | 4 (1 TIMEOUT) | 1 | 1 | 80.8 / 70.9 |
| 5 | il_crowd_v5b_035p_route_scatter_1 | jazz | 5 | 5 | 1 | 1 | 54.1 / 54.1 |
| 6 | il_snapshots_v2_09_lite_fg3 | jazz | 5 | 5 | 0 | 0 | 28.4 / 28.4 |
| 7 | il_crowd_v1_050p_mixed_0_lite_fg3 | silverbolt | 5 | 5 | 2 | 2 | 72.9 / 72.9 |
| 8 | il_eval_v11_50ped_bottom_left_fg3 | silverbolt | 5 | 5 | 1 | 3 | 34.4 / 34.4 |
| 9 | il_eval_sg11_50ped_fg3 | silverbolt | 5 | 5 | 0 | 0 | 28.1 / 28.1 |
| 10 | il_eval_v3_50ped_bottom_left_fg3 | silverbolt | 5 | 5 | 0 | 0 | 26.9 / 26.9 |
| | **total** | | **50** | **49** | **6** | **8** | |

Jazz's partial stage 7 (3 episodes, 0 contacts, 55.8 s, plus 1 CUT_OFF) is **superseded** and not in the total.

Clips (12.0 s each):

| clip | ped | min distance | robot speed | note |
|---|---|---|---|---|
| `t032_silverbolt_bestcase_nodyn_il_crowd_v1_050p_mixed_0_lite_fg3_ep01_contact_t64.0.mp4` | agent45 | 0.54 m | 0.10 m/s | contact lasted 0.12 s |
| `t032_silverbolt_bestcase_nodyn_il_crowd_v1_050p_mixed_0_lite_fg3_ep03_contact_t55.4.mp4` | agent11 | 0.51 m | 0.65 m/s | contact lasted 0.33 s |
| `t032_silverbolt_bestcase_nodyn_il_eval_v11_50ped_bottom_left_fg3_ep03_contact_t25.6.mp4` | agent23 | 0.45 m | 0.75 m/s | 3 short contacts at 25.6, 26.6 and 27.7 s |

## Problems / needs
- None blocking.
- **Left in the container (new untracked files; nothing existing was changed):** the v5 suite, `best_case_v5_s7to10_nodyn_rec.yaml`, the 4 scenario jsons and `arena_bringup/launch/start_trials_t041_shadow.launch`.
- **Staging copies a human can move to `_discarded` or remove:**
  - `~/t032_upload/` (497 MB), which duplicates what is on OneDrive
  - `~/il_share/t032/upload/` and `~/il_share/t032/out/` (root-owned)
  - `~/t032_dl/` (the downloads)
- Nothing from this run is still running. The stray `move_base_legacy_relay.py` (pid 1663454) noted in T025/T027 is still there and was left alone.
