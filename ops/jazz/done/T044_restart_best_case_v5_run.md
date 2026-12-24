# T044: restart T043's best_case_v5 run (stopped by hand at 11:31) and finish it
Status: needs-human (partially-done). The restarted run stopped at stage 7 because move_base_flex segfaulted again at 12:03:20 EST; the new watchdog stopped it cleanly. 33 of 50 episodes are complete and are scored, clipped and in the full video. Stages 8–10 did not run. The upload is **held**; see "Problems / needs".
When: 2026-12-24 11:33–12:20 EST on jazz

## Done
1. **Leftovers**
   - Nothing was running: no roslaunch, rosmaster, rviz, ffmpeg, record_view, il_score_labels, labels_keeper or watchdog, and no stale rviz on :95. `run_campaign.sh status` showed nothing running.
   - The only processes left were the persistent Xvfb :95 and dbus, plus an orphan `move_base_legacy_relay.py` from Dec 14. That relay has been there through every run since, and I left it alone.
   - I moved attempt 1 (`bestcase_nodyn_rec/` plus its launch log, 265 MB) to `/root/il_data/_discarded/t043_attempt1_stopped_by_hand/`. I also put a copy of its ROS task_generator log there.
2. **Was attempt 1 really stalled? Yes. The cause was the known jazz mbf segfault, not the RViz click.**
   - 10 episodes completed: stage 1 ×5 and stage 2 ×5.
   - `move_base_flex` died with **exit -11 at 11:27:14 EST**, according to the roslaunch ProcessMonitor log. Episode 9 then ran out its full 120 s timeout.
   - At 11:29:38 the benchmark reset into stage 3 and nothing happened after that. The last clock stamp in the launch log is 443.365, written at 11:29:38. The video is frozen on an empty map with no robot, peds or markers (`ops/jazz/t044/attempt1_last_frame.jpg`).
   - The T043 watchdog missed the crash because the "has died" line only reached the launch log when the launch was shut down at 11:31:38.
3. **Setup re-check: unchanged.**
   - The costmap file md5 is `1a4b11d6ecec184e78352b699212bb76`.
   - dynamic_gap is on `shadow_labels_local` and clean, at 434611f / cfb4057 / 4734b48.
   - md5s: `Planner.cpp` 9cfb3dc8…, `TrajectoryVisualizer.cpp` 8d117ca5…, `il_score_labels` 766cd3c0…, `arena.rviz` 2c34bc42….
   - `libdynamic_gap.so` was built at 09:19:46 and contains SHADOW.
   - Model md5 is `ba43bd2e3d98e664c9f4b9e8f1e7afab`.
   - `ped_agent.cpp` md5 is 248032250af5…, and VMAX is 0.25.
   - `start_trials_t041_shadow.launch` md5 is dc023a0e…, and the suite md5 is c3337434….
   - `xhost +local:root` on :1 worked.
4. **Relaunch at 11:34:40 EST, with exactly T043's commands:** record_view `second` on :95, `/root/share/t043/labels_keeper.sh`, the same roslaunch line, and data root `/root/il_data/bestcase_nodyn_rec`.
   - **One deviation, in the watchdog only:** `ops/jazz/t044/t044_watchdog.sh` is T043's watchdog plus one extra rule. If `mbf_costmap_nav` has been seen and is then missing for 60 s, it takes the same stop action.
5. **Start-up checks, all passed:**
   - Params: shadow true, path = base BC, `learned_gap_scorer` false, `man_gap` false, `/force_factor` 0.0, `/ped_vmax` 0.25, global `obstacle_layer` false, `semantic_layer/observation_sources` '', local `obstacle_layer` true, `projection_operator` false.
   - `costmap_check_t042.py`, 3 samples: global peds on lethal cells 0/14+0/18, 0/11+0/21, 0/6+0/26. Walls 20816/20816 lethal. Local costmap peds 16, 12, 7. **PASS.**
   - `costmap_ped_check.py`: 0/15 near, 0/17 far.
   - `/rto/manual_gap_sample` 10.0 Hz, schema 5, finite model_scores. `/rto/model_score_labels` 9.97 Hz. cmd_vel ~0.75.
   - Recording still: `ops/jazz/t044/recording_check.jpg` (luma 190).
6. **The run passed attempt 1's stall point** and went normally through stages 1–6.
   - **12:03:20 EST:** `[rto/move_base_flex-5] process has died [… exit code -11 …]`. This was in stage 7 (`il_crowd_v1_050p_mixed_0_lite_fg3`), episode 4/5 (episode 34 overall), about 58 s into the episode.
   - **12:04:16:** the watchdog logged `mbf_costmap_nav process gone for 60s -> stopping run`. The launch, video and labels_keeper all ended cleanly, and the container is idle.
   - Again, the launch log had no "has died" line until shutdown, so the new process check is what caught it.
7. **Scoring:** `score_t038.py` with run name `jazz_bestcase_nodyn` → `episodes_/contacts_jazz_bestcase_nodyn.csv`. They are in `/root/il_data/bestcase_nodyn_rec/scored/`, with copies in `ops/jazz/bestcase_nodyn/`.
8. **Clips and video** were made with `make_clips_t043.py`: 12 s clips centred on each contact, with the T041 overlay and the line "global planner: static map only (no dynamic agents in the global costmap)". I checked one frame: `ops/jazz/t044/clip_frame_check.jpg`.
   - The clips are in `/root/il_data/bestcase_nodyn_rec/clips/`, with copies in `ops/jazz/bestcase_nodyn/clips/`.
   - The full labelled video is `/root/il_data/bestcase_nodyn_rec/full/t043_jazz_bestcase_nodyn_v5_full_labelled.mp4` (217 MB). It covers the 34 recorded episodes, with episode 34 marked CUT_OFF.
9. I changed T043's status line to "superseded by T044" and pointed it to this report.

## Results
Per stage (the CUT_OFF episode is excluded from the counts):

| # | stage | episodes | goals | contact eps | contacts | mean time s (all / goal) |
|---|---|---|---|---|---|---|
| 1 | il_crowd_v5a_035p_mixed_edge_2 | 5 | 5 | 0 | 0 | 41.3 / 41.3 |
| 2 | il_crowd_v5a_035p_mixed_edge_0 | 5 | 5 | 0 | 0 | 40.4 / 40.4 |
| 3 | il_crowd_v5a_035p_mixed_edge_1 | 5 | 5 | 1 | 1 | 33.8 / 33.8 |
| 4 | il_crowd_v5b_035p_route_scatter_0 | 5 | 4 (1 TIMEOUT) | 1 | 1 | 80.8 / 70.9 |
| 5 | il_crowd_v5b_035p_route_scatter_1 | 5 | 5 | 1 | 1 | 54.1 / 54.1 |
| 6 | il_snapshots_v2_09_lite_fg3 | 5 | 5 | 0 | 0 | 28.4 / 28.4 |
| 7 | il_crowd_v1_050p_mixed_0_lite_fg3 | 3 (+1 cut by the mbf crash) | 3 | 0 | 0 | 55.8 / 55.8 |
| 8–10 | il_eval_v11_50ped_bottom_left_fg3, il_eval_sg11_50ped_fg3, il_eval_v3_50ped_bottom_left_fg3 | not run | | | | |
| | **total** | 33 | 32 | 3 | 3 | |

Clips (all GOAL episodes, 1 contact each):
- `t043_jazz_bestcase_nodyn_il_crowd_v5a_035p_mixed_edge_1_ep00_contact_t36.5.mp4`: agent5, min 0.53 m, robot 0.75 m/s
- `t043_jazz_bestcase_nodyn_il_crowd_v5b_035p_route_scatter_0_ep03_contact_t49.7.mp4`: agent23, min 0.54 m, robot 0.14 m/s
- `t043_jazz_bestcase_nodyn_il_crowd_v5b_035p_route_scatter_1_ep02_contact_t18.2.mp4`: agent10, min 0.52 m, robot 0.41 m/s

Parity diff: `ops/silverbolt/t027/parity.txt` does not exist on origin/ops yet (checked 11:39), so there is no diff.

## Problems / needs
- **Aditya: decide how to finish stages 7–10.** There have been two mbf segfaults on jazz today, about 6 and about 29 min into runs. The options are:
  - (a) A follow-up run of only the remaining episodes. That would be a new suite with stage 7 (2 episodes) plus stages 8–10 (5 each), a new data root such as `bestcase_nodyn_rec_part2`, and the same launch, helpers and checks. Scoring and the upload would then combine both parts.
  - (b) Rerun the whole suite.
  - (c) Accept 33/50 and upload now.

  I did not start another sim on my own (rule 8), and the task does not say what to do if the run crashes.
- **Upload held:** nothing has gone to `gtonedrive:best_case_MGS_scenarios_1221_v5/dg_nodyn_labels/jazz/` (it does not exist yet). The upload is ready to go: scored CSVs, clips and the full video are in `/root/il_data/bestcase_nodyn_rec/{scored,clips,full}`. I held it so that a partial 33/50 set does not look like the finished result. Say "upload partial" if you want it now.
- **Watchdog:** the T041/T043 log-grep watchdog cannot detect mbf crashes on jazz, because the robot sub-launch's "has died" line is only written at shutdown. Future runs should use `t044_watchdog.sh` or something like it, which checks the `mbf_costmap_nav` process.
- The mbf segfault itself (exit -11; also seen in T040 attempt 2) is still not understood. The mbf stdout log is empty; there is no core dump or backtrace.
