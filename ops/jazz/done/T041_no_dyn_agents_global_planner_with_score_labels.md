# T041: DynamicGap with no dynamic agents in the global planner, v2..v6, RViz-recorded with the purple plan and score labels
Status: needs-human. The setup is done and the recording works, but **the costmap change does not remove pedestrians from the global costmap**. I stopped the run after 3 episodes of v2 and ran nothing to count.
When: 2026-12-24 10:05–10:30 EST on jazz

## Done
1. **Pre-checks**
   - Nothing was running: the campaign was idle, and there was no roslaunch, rosmaster, rviz or ffmpeg; only Xvfb :95.
   - No stale `rviz_recording` processes on :95.
   - `xhost +local:root` on :1 OK.
   - dynamic_gap was on `mgs_bc` @ 4734b48 and clean.
   - The pedsim T029 patch is in place (`ped_agent.cpp` md5 `248032250af5…`, `forceFactorRobot = 0.0`).
   - `VMAX = lp("VMAX", 0.25)`.
   - `projection_operator: false`.
   - Base BC model `/root/il_data/models/aditya_ewan_r0_retrain_seed2/gap_scorer.json` md5 **`ba43bd2e3d98e664c9f4b9e8f1e7afab`**.
2. **Costmap file**: `simulation-setup/entities/robots/rto/configs/costmaps/global_costmap_params.yaml`
   - Repo state: branch `imitation_learning` @ `fc62229`. ac375646 is an ancestor, but the later commit `cdcebb6` ("added empty modified for gru testing") emptied the file again.
   - Before: empty (0 bytes), backed up as `.bak_nodyn` (md5 d41d8cd9…).
   - After: `global_frame: map` / `static_map: true` (md5 ffd4f7e3…). git status: ` M` on that file plus the untracked `.bak_nodyn`.
   - After launch: `/rto/move_base_flex/global_costmap/global_frame` = map and `static_map` = true.
   - **But the plugins are still `static_layer, obstacle_layer, inflation_layer`**, with obstacle_layer reading `scan` on `modified_scan`. See Problems.
3. **Local code**, in the container's dynamic_gap, on the new branch `shadow_labels_local` (no upstream, not pushed):
   - `cfb4057`: `git am shadow_labels_local.patch`. I used a per-command identity `-c user.name=jazz-local`, because the container has no git identity; I did not change the global config.
   - `434611f` "LOCAL ONLY: score labels …": `score_labels/dynamic_gap.patch` applied cleanly. `il_score_labels` is `chmod +x`. In `arena.rviz` I enabled the `/rto/relevant_global_plan_snippet` MarkerArray under Dynamic Gap/Trajectories (it existed but was disabled). arena-rosnav.patch was not applied.
   - `catkin build dynamic_gap` OK; `libdynamic_gap.so` contains the SHADOW code.
   - `test_il_score_labels.py`: **7 tests OK**.
4. **Run** (attempt 1, 10:20 EST)
   - Suite `arena_bringup/configs/benchmark/suites/ewan_daniel_v2v6_nodyn_rec.yaml`, created new with no overwrite (md5 70c732eb…). It is v2..v6 from ewan_replicate_1222.yaml, 5 episodes each, 180 s.
   - Shadow params: a copy of start_trials.launch, `arena_bringup/launch/start_trials_t041_shadow.launch`, that adds only `/learned_gap_scorer_shadow true` and `/learned_gap_scorer_path <base BC>`. It is launched with `benchmark_launch_file:=start_trials_t041_shadow.launch`, so the benchmark relaunch uses it too. Copies of both files are in `ops/jazz/t041/`.
   - Helpers: `labels_keeper.sh` (restarts `il_score_labels __ns:=/rto` when it dies or the master is replaced) and the mbf watchdog. Both are in `ops/jazz/t041/`.
   - **Checks, all passed within 3 min:**
     - The params are on the server: shadow true, path set, `learned_gap_scorer` false, `man_gap` false, `/force_factor` 0.0, `/ped_vmax` 0.25.
     - cmd_vel is non-zero (0.50, −0.56).
     - `/rto/manual_gap_sample` runs at 10.0 Hz, schema 5, with finite `model_score`s (e.g. 0.29, 1.8, −1.15 …).
     - `/rto/model_score_labels` publishes at 10 Hz (e.g. `* 15% (0.6)`, `60% (1.9)`).
     - The recording still `ops/jazz/t041/recording_check.jpg` (luma 190) shows RViz with the robot, peds, DynamicGap trajectories, the **purple global plan** and the `NN% (score)` labels.
   - **Global costmap check failed** (`ops/jazz/t041/costmap_ped_check.py`): I took 3 samples of lethal (100) global-costmap cells within 0.3 m of a ped standing in free map space.
     - Peds within 4.8 m of the robot: **4/7, 9/12, 11/15 marked**.
     - Peds farther away: 6/43, 1/38, 1/35 marked (leftover marks).
     - So the pedestrians are still in the global costmap.
   - I stopped the run (SIGINT to the benchmark, then roslaunch) after v2 episodes 0–2. The data is moved to `/root/il_data/_discarded/t041_attempt1_peds_still_in_global_costmap/` (120 MB, including screen.mkv). Steps 5 (scoring, clips, upload) were not done.
5. `ops/jazz/t041/REVERT.md` is written. All changes are left in place.

## Results
- No scored episodes, so there is no per-env table and there are no clips. Before numbers for reference: T035 `jazz_ff0` v2..v6 had 5/25 contact episodes, all on v6; T040 had v6 at 6/10.
- The recording + shadow + labels setup works. It can be rerun as is, by the same commands as in step 4, once the costmap question is settled.

## Problems / needs
- **needs-human (Abdel/Aditya): commit ac375646 does nothing here.**
  - The shared `simulation-setup/configs/costmaps/global_costmap_params.yaml` already contains exactly `global_frame: map` / `static_map: true`, and costmap_nav.launch loads it into `global_costmap` before the robot file. So adding the same two lines to the rto file changes no parameter.
  - With no `plugins` list, costmap_2d uses its pre-hydro loader. That loader *always* adds an ObstacleLayer, which uses the common `obstacle_layer` (laser `modified_scan`, which sees peds), plus inflation.
  - So the global planner (NavfnROS) still sees the pedestrians, both before and after the change.
  - A fix that would really remove them: in the rto `global_costmap_params.yaml`, set the plugins explicitly:
    ```
    plugins:
      - {name: static_layer, type: "costmap_2d::StaticLayer"}
      - {name: inflation_layer, type: "costmap_2d::InflationLayer"}
    ```
  - I did not apply that fix, because it goes beyond what the task specified. Say if you want it and I'll apply it locally, verify with `costmap_ped_check.py` that peds no longer appear, and run the full v2..v6.
  - Silverbolt's T025 will hit the same issue.
- The planner log line "learned gap scorer SHADOW … loaded" is not visible: the `ros.dynamic_gap.Planner` logger level is `fatal` (from `get_loggers`), so its INFO lines are dropped. The finite `model_score`s show the scorer is loaded.
- The jazz T040 note still applies: the watchdog is ready for the mbf segfault. It did not fire this time.
