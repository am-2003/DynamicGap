# T043: DynamicGap on best_case_MGS_scenarios_1221_v5, all 10 stages, no dynamic agents in the global planner, recorded with softmax labels
Status: superseded by T044 (`ops/jazz/done/T044_restart_best_case_v5_run.md`). Attempt 1 (started 11:21 EST) stalled after move_base_flex segfaulted at 11:27:14, and Aditya stopped it at 11:31. T044 restarted the run and does the scoring, clips, upload and parity diff.
When: 2026-12-24 11:20– EST on jazz

## Done
1. **Leftovers from the stopped T042**
   - Still running: `labels_keeper.sh` (t041 copy), an `rviz_recording` on :95 (container pid 3283193), and the host `/tmp/t042_watchdog.sh`. There was no roslaunch, rosmaster, ffmpeg or record_view. I stopped all three.
   - `run_campaign.sh status` showed nothing running.
   - I moved `/root/il_data/ewan_nodyn_rec/` (487 MB) and `ewan_nodyn_rec_launch.log` to `/root/il_data/_discarded/t042_stopped_swap/`.
2. **Costmap**: the 41b5849 file was **already installed** by the stopped T042 (its log shows it was copied from silverbolt's uploaded `global_costmap_params_used.yaml`).
   - So the note in the task ("only the two ac375646 lines") was out of date. Nothing needed changing.
   - Current md5 is `1a4b11d6ecec184e78352b699212bb76`.
   - Backups `.bak_nodyn` (empty) and `.t041_two_lines_only` (ffd4f7e3…) sit beside it.
3. **Setup values** (all as required):
   - `ped_agent.cpp` md5 `248032250af5ebd4c1bebdd48984a58a`, with `forceFactorRobot = 0.0`.
   - `VMAX = lp("VMAX", 0.25)`.
   - `projection_operator: false` in the file; at runtime `/rto/move_base_flex/DynamicGapPlannerROS/projection_operator` = false.
   - dynamic_gap is on `shadow_labels_local`, clean:
     ```
     434611f LOCAL ONLY: score labels (il_score_labels, test, docs, arena.rviz) + global plan snippet display enabled (T041, do not push)
     cfb4057 LOCAL ONLY: shadow scoring (/learned_gap_scorer_shadow) + purple global plan snippet
     4734b48 il_pick_ckpt: --min-valid (drop crash-shortened runs), contact time as tie-break
     ```
   - md5s: `src/Planner.cpp` 9cfb3dc8014eb435913066d9a6e2ca2c, `src/visualization/TrajectoryVisualizer.cpp` 8d117ca560c0c6d9d340c87978979958, `il_tools/il_score_labels` 766cd3c039eb391bab30ab4e9ed7e27e, `rviz/arena.rviz` 2c34bc42aa798645cda9be60f69cddec.
   - `libdynamic_gap.so` was built 09:19:46, after the sources (09:19:18), and contains SHADOW.
   - Shadow scorer `aditya_ewan_r0_retrain_seed2/gap_scorer.json` md5 `ba43bd2e3d98e664c9f4b9e8f1e7afab`.
   - `start_trials_t041_shadow.launch` md5 dc023a0e…, the same as `ops/jazz/t041/`.
4. **Suite**: `best_case_MGS_scenarios_1221_v5.yaml` (md5 ee914383…) and all 10 scenario jsons were present. Their md5s are **identical to the OneDrive copies**. Nothing was downloaded into the workspace; the OneDrive copies were read in /tmp only for the comparison.
   - New suite `best_case_v5_all_nodyn_rec.yaml` (md5 c33374349ca8cf0b02e7b279feb323cf): a header comment plus the v5 file unchanged. The file did not exist before. A copy is in `ops/jazz/t043/`.
5. **Parity**: `ops/parity_check.sh` output is saved to `ops/jazz/t043/parity.txt`.
6. **Launch**: the same commands as T041 step 4.
   - The data root is `/root/il_data/bestcase_nodyn_rec`.
   - The helper copies differ only in that data path: `ops/jazz/t043/labels_keeper.sh` and `t043_watchdog.sh`.
   - record_view.sh is in `second` mode on :95. `xhost +local:root` on :1 succeeded.
7. **First-3-minute checks, all passed:**
   - Params: shadow true, path = base BC, `learned_gap_scorer` false, `man_gap` false, `/force_factor` 0.0, `/ped_vmax` 0.25, global costmap `obstacle_layer/enabled` false, `semantic_layer/observation_sources` '', local `obstacle_layer` enabled.
   - `costmap_check_t042.py`, 3 samples: global peds on lethal cells 0/16+0/16, 0/14+0/18, 0/15+0/17. Walls 20816/20816 lethal. Local costmap still sees peds (13, 15, 17 hits). **PASS.**
   - `ops/jazz/t041/costmap_ped_check.py`: 0/15 near, 0/17 far.
   - `/rto/manual_gap_sample` 9.9 Hz, schema 5, finite model_scores. `/rto/model_score_labels` 10.0 Hz (e.g. `80% (1.6)`, `* 6% (-1.1)`). cmd_vel ~0.70.
   - Recording still `ops/jazz/t043/recording_check.jpg` (luma 191): robot, peds, trajectories, purple plan, `NN% (score)` labels.
   - At 11:26 the run was on episode 6, with no mbf death. The watchdog is running.
8. Prepared `ops/jazz/t043/make_clips_t043.py`: make_clips_t042.py with best_case_v5 labels and file names, 12 s clips centred on the first contact, and the "global planner: static map only" line.
9. Added a T043 section to `ops/jazz/t041/REVERT.md`. All changes are left in place.

## Results
- Pending the run (50 episodes).

## Problems / needs
- None so far. `/benchmark_run_timeout` shows 180 (the launch default, as in T041). The per-stage timeouts in the suite are 120/60/110.
- `ops/silverbolt/t027/parity.txt` does not exist yet in this clone, so the diff comes later.
