# T025: DynamicGap with no dynamic agents in the global planner, Ewan v7..v11, RViz-recorded with purple global plan and softmax labels (LOCAL changes)
Status: done. The run was recorded and clean on attempt 2. **Read Problems #1:** the two ac375646 lines alone did *not* remove the peds, so I also applied Abdel's follow-up commit 41b5849.
When: 2026-12-24 10:05–10:55 EST on silverbolt

## Done
1. **Pre-checks: all passed.**
   - Nothing was running: campaign status "nothing running", and no roslaunch, rosmaster, il_eval, rviz, Xvfb or ffmpeg.
   - There was no `:95` display and no stale `rviz_recording`, so there was nothing to kill.
   - dynamic_gap was on `mgs_bc` @ 4734b48 and clean.
   - Pedsim T029 patch is in place: `ped_agent.cpp` md5 `248032250af5…` (`: 0.0` fallback), same as jazz.
   - `constants.py:214 VMAX = lp("VMAX", 0.25)`; `dgap_local_planner_params.yaml: projection_operator: false`.
   - Base BC model `aditya_ewan_r0_retrain_seed2/gap_scorer.json` exists, md5 **`ba43bd2e3d98e664c9f4b9e8f1e7afab`**.
   - Scenarios v7..v11 are all clean in git at the same commits jazz T035 describes (7f23691 Ankit Jul-12; v9 8c7f58a). Each has 50 peds, with the same start/goal as T035.
     - **v11 md5 `e296df92efb5c004d813933211aa9c81` = jazz's** (jazz T024 log).
     - jazz never recorded md5s for v7–v10. Silverbolt's are: v7 `d96a9791…`, v8 `cc10ef66…`, v9 `9ea177a5…`, v10 `f074922b…`.
2. **Global costmap** (`simulation-setup/entities/robots/rto/configs/costmaps/global_costmap_params.yaml`). simulation-setup is on `imitation_learning` @ fc62229; its only other local edit is projection_operator.
   - Before: empty file (md5 `d41d8cd9…`, same as git HEAD). The July commit cdcebb6 had emptied it.
   - Backup: `.bak_nodyn` (empty).
   - Attempt 1 used the task's two lines (`global_frame: map`, `static_map: true`); a backup of that version is `.t025_two_lines_only`. Result: **peds were still in the global costmap.**
   - Attempt 2 file (md5 `1a4b11d6…`, copy in the OneDrive `scripts/`): those two lines plus 41b5849's `obstacle_layer: {enabled: false}` and `semantic_layer: {observation_sources: ""}`.
   - Checked live in attempt 2 under `/rto/move_base_flex/global_costmap/`:
     - `global_frame: map`, `static_map: true`, `obstacle_layer/enabled: false`.
     - plugins = static_layer, obstacle_layer, inflation_layer (the legacy pre-Hydro loader).
     - **0 of 50 peds on lethal cells that are free in `/map`.** Attempt 1 had 14 of 50.
3. **Local code:** container dynamic_gap, new local branch **`shadow_labels_local`**, never pushed.
   - f6c1553 is `git am` of `shadow_labels_local.patch` (shadow scorer + purple snippet).
   - 79e2f2c is a local commit: "LOCAL ONLY (T025 silverbolt, do not push) …". It contains:
     - Anthony's `dynamic_gap.patch`, applied cleanly with `git apply`: il_score_labels (chmod +x), its test, docs, and the arena.rviz "Model scores" MarkerArray on `/rto/model_score_labels`.
     - arena.rviz: the existing MarkerArray `/rto/relevant_global_plan_snippet` under Dynamic Gap/Trajectories switched to `Enabled: true`.
   - The repo uses the throwaway local committer identity `silverbolt-local`, with no trailers.
   - `catkin build dynamic_gap` succeeded (12/12 packages), and `libdynamic_gap.so` contains the SHADOW code.
   - `test_il_score_labels.py`: **Ran 7 tests, OK**.
4. **Run.** Suite `ewan_daniel_v7v11_nodyn_rec.yaml`: new, written with noclobber, md5 `d41c56a1…`. It is the v7..v11 stages of T035, 5 episodes each, timeout 180 s. Copy at `t025/`.
   - Driver: `t025/t025_run.sh`.
     - It starts Xvfb :95 (1400x1050x24), then `record_view.sh … second` (IL_SOFTWARE_GL=1), then the task's exact roslaunch with DISPLAY=:1.
     - `learned_gap_scorer` and `man_gap` are not set; both read false at runtime.
   - **How the shadow params get onto the parameter server:** `t025/t025_supervise.py`. I left arena-rosnav untouched. It puts `/learned_gap_scorer_shadow true` and `/learned_gap_scorer_path` on every new rosmaster within 0.2 s, which covers the benchmark relaunch.
     - It keeps re-asserting the path, because start_trials.launch uploads `learned_gap_scorer_path:=""` itself.
     - It runs `rosrun dynamic_gap il_score_labels __ns:=/rto` once `benchmark_resume` is true. It started once and never needed a restart.
     - It is also the mbf watchdog (jazz T040 style). The watchdog never fired.
   - **Attempt 1 (10:20) was stopped after about 3 min** and moved to `/root/il_data/_discarded/t025_attempt1_scorer_path_reset_peds_in_global_costmap/`. Two faults:
     - All `model_score`s were NaN and there were no labels, because the launch had overwritten the path with "".
     - Peds were still in the global costmap.
   - **Attempt 2 (10:24–10:44 EST) was clean.** Checks at +2 min:
     - cmd_vel non-zero (DynamicGap drives).
     - `/rto/manual_gap_sample` at 9.97 Hz with 5/5 finite scores, `selected_idx = dg_pick_idx`, source NONE.
     - `/rto/model_score_labels` at 10.0 Hz (`* 94% (2.8)`, `3% (-0.7)`, `2% (-1.0) !`, …).
     - `/force_factor 0.0`, `/ped_vmax 0.25`.
     - **Still `t025/recording_check.jpg`:** RViz with robot, peds, DynamicGap trajectories, the purple global plan, and `* 97% (2.2)` / `1% (-2.8)` labels. Mean luma 190, 26 fps.
     - screen.mkv kept growing: 28 MB, 203 MB, 348 MB, then 392 MB final.
   - Episodes: 25/25 done, `video_done` written. The only "has died" lines are the two rosmasters being SIGTERMed (at the relaunch and at the end).
5. **Scoring:** `score_t038.py` unchanged, run `silverbolt_ff0_nodyn`.
   - Clips: `t025/make_clips_t025.py`. This is make_clips_t040.py with "silverbolt" in line 1 and a fixed yellow bottom line, "global planner: static map only (no dynamic agents in the global costmap)". It is on its own line because it did not fit in line 1 at 1280 px.
   - Per-episode RTF is 0.585–0.604.
   - **Upload:** `rclone copy` to `gtonedrive:ewan_replicate_1222/nodyn_global_planner/silverbolt/`. `check --size-only`: **17 matching, 0 differences.**
     - Contents: clips + clips.csv, the full labelled mp4, CSVs, suite, scripts + the costmap file used, recording_check.jpg, REVERT.md, and `raw/` (screen.mkv, video_start_wall.txt, episodes.csv).
6. **Changes left in place.** `t025/REVERT.md` has the exact commands to restore the costmap file, switch back to `mgs_bc` and rebuild. Xvfb :95 (which I started) is stopped. Nothing is running.

## Results
Contact = ped centre ≤ 0.55 m. Results are contact episodes per env.

| env | silverbolt no-dyn global planner (this) | jazz_ff0 T035 (dyn global costmap) | jazz T040 rec | mean time s (this / jazz T035) | closest ped m (this) |
|---|---|---|---|---|---|
| v7 | **0/5**, 5 GOAL | 0/5 | – | 37.1 / 42.6 | 0.650 |
| v8 | **0/5**, 5 GOAL | 0/5 | – | 27.6 / 30.6 | 0.553 |
| v9 | **0/5**, 5 GOAL | 0/5 | – | 34.8 / 39.3 | 0.588 |
| v10 | **0/5**, 5 GOAL | 0/5 | – | 20.9 / 19.4 | 0.641 |
| v11 | **2/5** (ep 0, 2), 5 GOAL | 0/5 | 4/10 | 23.7 / 19.5 | 0.460 |
| total | **2/25 contact eps, 25/25 GOAL** | 0/25 | | | |

- Read: v7–v10 are unchanged (0 contacts) and a little faster (−3 to −5 s on v7–v9).
- v11 has 2/5 contact episodes. That is between jazz T035's 0/5 and T040's 4/10, so v11 was already this variable with the dynamic costmap.
- For reference, sunstreaker's sun_ff0 had v7 2/5, v9 1/5 and v11 4/5.
- All contacts are grazes. Episodes within a stage are near-deterministic.
- Clips in `ops/silverbolt/ewan_nodyn/clips/`, each 12.0 s:

| clip | first contact t | min m | length s | ped | robot m/s | size |
|---|---|---|---|---|---|---|
| t025_silverbolt_dgap_ff0_nodyn_v11_ep00_contact_t23.6.mp4 | 23.6 | 0.460 | 1.38 | agent26 | 0.74 | 1.32 MB |
| t025_silverbolt_dgap_ff0_nodyn_v11_ep02_contact_t5.8.mp4 | 5.8 | 0.496 | 1.16 | agent42 | 0.74 | 1.37 MB |

- Full labelled video `t025_silverbolt_dgap_ff0_nodyn_v7v11_full_labelled.mp4` (148 MB, ~20.5 min) is on OneDrive only.
- CSVs are in `ops/silverbolt/ewan_nodyn/`.
- Data is in `/root/il_data/ewan_nodyn_rec/`:
  - session `il_gap_selection/dgap_26-12-24_09-24-05_ewan_50ped_daniel_v7/` (all 5 stages)
  - `video/screen.mkv`
  - `scored/`, `clips/`, `full/`, `logs/`

## Problems / needs
1. **Needs a decision (Abdel/Aditya): ac375646 alone does not remove dynamic agents.**
   - The system default `configs/costmaps/global_costmap_params.yaml` already has `global_frame: map` / `static_map: true`, so adding those two lines to the rto file changes nothing.
   - The global costmap still loads an `obstacle_layer` fed by rto's laser (`modified_scan`, marking on). In attempt 1, 14 of 50 peds sat on lethal global-costmap cells.
   - Abdel's next commit, 41b5849 (2026-05-02), says: "last commit was wrong, i pasted the wrong thing in. Now dynamic agents have been removed". It disables `obstacle_layer` (and empties `semantic_layer`). I added those lines and the check passed (0 peds).
   - This goes beyond the literal task text. It is reversible; backups are in place.
   - **jazz T041 (v2..v6) should use the same file**, or the two halves differ. Note that `obstacle_layer: enabled: false` also hides any non-map static obstacle from the global planner. gru_learn has none.
2. The planner log line "learned gap scorer SHADOW … loaded" never shows up in the ROS logs. mbf runs with `output="log"`, its stdout log is empty (block-buffered), and rosout.log doesn't carry it.
   - The evidence that shadow mode loaded is the finite `model_score`s (only the shadow path sets them while `learned_gap_scorer` is false).
   - Attempt 1 shows the converse: with an empty path, every score was NaN.
3. Labels only show while il_score_labels gets samples. In the contact still they are not visible at that instant, but they are throughout the recording check.
4. A pre-existing stray `move_base_legacy_relay.py` (pid 1663454, an older run's) is still in the container. I left it alone. Data was moved, not deleted.
