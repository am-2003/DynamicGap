# T027: Ewan v2..v6, DynamicGap with no dynamic agents in the global planner (41b5849), recorded with labels
Status: done. 25/25 episodes recorded, scored, clipped and uploaded. The combined 10-env table is written.
When: 2026-12-24 11:05–11:50 EST on silverbolt. The run itself was 11:15:41–11:40:44 EST; container logs use CST, one hour earlier.

## Done
1. **Pre-checks: all passed.**
   - Nothing was running: campaign idle; no roslaunch, rosmaster, il_eval, rviz, ffmpeg or Xvfb. The only process left is the stray `move_base_legacy_relay.py` (pid 1663454), the same one T025 noted.
   - **T026 had never started.** There is no `done/T026*`, no T026 data in `/root/il_data`, and nothing was running. So there was nothing to move to `_discarded/t026_stopped_swap/`.
   - Base BC model md5 `ba43bd2e3d98e664c9f4b9e8f1e7afab`; `VMAX = lp("VMAX", 0.25)`; `projection_operator: false`.
2. **Costmap file: unchanged from T025, re-verified.**
   - `simulation-setup/entities/robots/rto/configs/costmaps/global_costmap_params.yaml` md5 **`1a4b11d6ecec184e78352b699212bb76`**. That is T025's attempt-2 file: the two ac375646 lines plus `obstacle_layer: {enabled: false}` and `semantic_layer: {observation_sources: ""}`.
   - Backups `.bak_nodyn` (empty, d41d8cd9…) and `.t025_two_lines_only` (ffd4f7e3…) are still there.
   - **Checked against the real 41b5849 diff**, which exists in the container's simulation-setup git and is an ancestor of HEAD fc62229. Its rto file *replaces* the two lines with exactly those two layer settings.
     - Our file additionally keeps `global_frame: map` / `static_map: true`.
     - Those two lines are already the values from the shared `configs/costmaps/global_costmap_params.yaml`, so the live parameters are identical to 41b5849's.
   - 41b5849 also changed `Q_f` 0.01 → 4.0 in `configs/mbf/local/dgap_local_planner_params.yaml`. Later commits superseded that: the current value is `Q_f: 0.05 # for fmm: 4.0`, the same as jazz's and as T025's runs. Not touched; see Problems.
   - dynamic_gap is still on local branch `shadow_labels_local` @ 79e2f2c (f6c1553 + 79e2f2c on 4734b48), clean. `libdynamic_gap.so` (built 09:18 for T025) contains the SHADOW code.
3. **Suite and scenarios.**
   - `arena_bringup/configs/benchmark/suites/ewan_daniel_v2v6_nodyn_rec.yaml` was written new (noclobber), copied from `ops/jazz/t041/`. md5 `70c732eb…` = jazz's.
   - Parsed check: its 5 stages are identical to the v2..v6 stages of `ops/jazz/t035/ewan_replicate_1222.yaml` (5 episodes each, 180 s).
   - Scenario jsons (clean in git, last commit 7f23691). md5s match jazz's `parity.txt` (v2, v3, v4, v6) and silverbolt T020 (v5; jazz's parity does not list v5):

     | scenario | md5 |
     |---|---|
     | v2 | `9130ec4356…` |
     | v3 | `72ca94e008…` |
     | v4 | `ef8b2e5fd6…` |
     | v5 | `0d07dc84cb…` |
     | v6 | `8f30074d33…` |
4. **Launch: exactly as T025.**
   - `t027_run.sh` is T025's `t025_run.sh` with only the suite name changed. The diff is in `t027/`.
   - The same `t025_supervise.py` (unchanged) puts the shadow params on every master, runs `il_score_labels` and acts as the mbf watchdog.
   - `record_view.sh … second` on a fresh `Xvfb :95` (1400x1050x24); `xhost +local:root` on :1 OK.
   - Data root: `/root/il_data/ewan_nodyn_rec_v2v6/`.
5. **Checks in the first 3 min: all passed.**
   - Params: `/learned_gap_scorer_shadow true`, path = base BC, `learned_gap_scorer false`, `man_gap false`, `/force_factor 0.0`, `/ped_vmax 0.25`.
   - Global costmap: `global_frame map`, `static_map true`, `obstacle_layer/enabled false`, `semantic_layer/observation_sources ''`.
   - **`costmap_ped_check.py`, 3 samples: 0/12, 0/14 and 0/8 peds near the robot, and 0/38, 0/36 and 0/42 farther away, on lethal global-costmap cells.**
     - All 50 peds were in free map space.
     - Walls are still lethal: 29306 lethal cells, constant across samples (static map only).
   - **Local costmap unchanged:**
     - Plugins obstacle_layer + inflation_layer, `obstacle_layer/enabled true`, `global_frame odom`, `static_map false`.
     - rto `local_costmap_params.yaml` is unmodified in git.
     - It still sees peds: 12 of the 14 peds inside it have a lethal cell within 0.3 m.
   - cmd_vel non-zero (0.72, −0.22): DynamicGap drives.
   - `/rto/manual_gap_sample` at 10.0 Hz with finite `model_score`s (−0.27, 1.17, −0.86 …), `selected_idx` = DynamicGap pick, source 0.
   - `/rto/model_score_labels` at 10.0 Hz (`86% (0.9)`, `* 14% (-0.9)`).
   - **Recording still `ops/silverbolt/t027/recording_check.jpg`** (video t = 150 s, luma 162). It shows RViz with robot, peds, DynamicGap trajectories, the purple plan snippet and the `* 100% (-1.1)` label.
     - My first grab was black (luma 0) only because `-sseof` was seeking into a file still being written; frames at t = 30/90/150 s have luma 190/189/162.
     - That black jpg is in `t027/_discarded/`.
6. **Run.**
   - 25/25 episodes, `video_done` written.
   - screen.mkv grew steadily: 23 MB, 64 MB, 241 MB, 412 MB, then 464 MB final (1497 s).
   - The watchdog never fired (no `MBF_DIED`). `il_score_labels` started once and never needed a restart. The only "has died" lines are the two rosmaster SIGTERMs (benchmark relaunch and end).
7. **Scoring and clips.**
   - Scored with `score_t038.py` (unchanged), run `silverbolt_ff0_nodyn`.
   - Clips and full video from `make_clips_t027.py`. That is `make_clips_t025.py` with only the output names changed (`t027_…`, `…_v2v6_full_labelled.mp4`); the overlay, including the yellow "global planner: static map only" line, is the same.
   - RTF 0.54–0.61.
8. **Files.**
   - In ops: `ops/silverbolt/ewan_nodyn/episodes_silverbolt_ff0_nodyn_v2v6.csv`, `contacts_…_v2v6.csv`, `clips/t027_*.mp4`, `clips/clips_t027_v2v6.csv`. The `_v2v6` names avoid overwriting T025's CSVs and `clips.csv`.
   - `ops/silverbolt/ewan_nodyn/combined_v2v11.md`: the combined 10-env table.
   - `ops/silverbolt/t027/`: `t027_run.sh`, `make_clips_t027.py`, the suite, `recording_check.jpg`, `clip_v6_ep00_contact_frame.jpg`, `parity.txt`.
9. **Upload** with `rclone copy` to `gtonedrive:ewan_replicate_1222/nodyn_global_planner/silverbolt/`. `check --size-only --one-way`: **15 matching, 0 differences**.
   - T027 files have their own names, and T025's files are untouched:
     - clips + `clips_t027_v2v6.csv`
     - `t027_silverbolt_dgap_ff0_nodyn_v2v6_full_labelled.mp4` (176 MB, 25 min)
     - CSVs, `combined_v2v11.md`, the suite, `recording_check_t027.jpg`
     - `scripts/t027_run.sh` and `scripts/make_clips_t027.py`
     - `raw_v2v6/` (screen.mkv, video_start_wall.txt, episodes.csv)
10. **Parity.** `docker exec -i il_aditya bash -s < ops/parity_check.sh > ops/silverbolt/t027/parity.txt`: rc 0, 108 lines, empty stderr. Against T020's `parity_mgs1222.txt`, the only differences are:
    - dynamic_gap on `shadow_labels_local` @ 79e2f2c (was mgs_bc c2e7ace668)
    - the rto global costmap file (md5 1a4b11d6ec)
    - `arena_bringup/configs/task_generator_11311.yaml`, which shows as modified. The task generator rewrites it at launch (seed, scenario v2, timeout 180; mtime = this run's start). It is runtime state, not a code change.
11. **Left in place.**
    - The costmap file, the local dynamic_gap branch and the build: `ops/silverbolt/t025/REVERT.md` still applies.
    - New untracked suite `ewan_daniel_v2v6_nodyn_rec.yaml`; `/root/il_data/tools/t027_run.sh` and `make_clips_t027.py`; data in `/root/il_data/ewan_nodyn_rec_v2v6/`.
    - Xvfb :95 (which I started) is stopped. Nothing is running except the old stray relay.

## Results
Contact episodes per env (contact = ped centre ≤ 0.55 m); all 25 episodes reached the goal.

| env | **no-dyn (this, T027)** | which ep | jazz_ff0 T035 | jazz T040 rec | sun_ff0 T035 | mean time s (this / jazz_ff0) | closest ped m (this / jazz_ff0) |
|---|---|---|---|---|---|---|---|
| v2 | **0/5** | – | 0/5 | – | 0/5 | 28.7 / 31.8 | 0.793 / 0.675 |
| v3 | **1/5** | 3 | 0/5 | – | 2/5 | 27.3 / 27.4 | 0.468 / 0.567 |
| v4 | **1/5** | 3 | 0/5 | – | 0/5 | 47.8 / 40.5 | 0.495 / 0.719 |
| v5 | **0/5** | – | 0/5 | – | 0/5 | 29.4 / 29.8 | 0.782 / 0.812 |
| v6 | **1/5** | 0 | 5/5 | 6/10 | 4/5 | 37.4 / 39.9 | 0.489 / 0.497 |
| total | **3/25, 25/25 GOAL** | | 5/25 (all v6) | | 6/25 | | |

- **v6 improves: 1/5 here, against 5/5 in jazz T035 and 6/10 in T040.** That was the only env with contacts on jazz.
- v3 and v4 each have one graze that jazz did not have. Sunstreaker's sun_ff0 already had v3 at 2/5 with the dynamic costmap.
- **Combined v2..v11 with T025: 5/50 contact episodes, 50/50 GOAL**, against jazz_ff0's 5/50 (sun_ff0 13/50). The total is the same, but the contacts are spread over v3, v4, v6 and v11 instead of all on v6. Full table: `ops/silverbolt/ewan_nodyn/combined_v2v11.md`.
- All contacts are short grazes (min 0.47–0.50 m, ≤ 1.03 s). At 5 episodes per env, 0/5 vs 1/5 is within the run-to-run spread already seen on this suite.
- Clips (12.0 s each), in `ops/silverbolt/ewan_nodyn/clips/`:

| clip | first contact t | min m | contact s | ped | robot m/s | size |
|---|---|---|---|---|---|---|
| t027_silverbolt_dgap_ff0_nodyn_v3_ep03_contact_t29.3.mp4 | 29.3 | 0.468 | 0.41 | agent12 | 0.75 | 1.20 MB |
| t027_silverbolt_dgap_ff0_nodyn_v4_ep03_contact_t31.0.mp4 | 31.0 | 0.495 | 1.03 | agent14 (+agent46) | 0.53 | 1.44 MB |
| t027_silverbolt_dgap_ff0_nodyn_v6_ep00_contact_t19.9.mp4 | 19.9 | 0.489 | 0.44 | agent25 | 0.58 | 1.44 MB |

## Problems / needs
1. **Not a blocker: 41b5849 differs from our file in two ways.**
   - It removes the two ac375646 lines. They are redundant (the shared costmap file sets the same values), so the live parameters are the same.
   - It also sets `Q_f: 4.0` in `dgap_local_planner_params.yaml`. Later commits changed this to `0.05 # for fmm: 4.0`, which is what jazz, T025 and this run use. I left it alone because the task is about the global costmap only.
   - If Abdel meant `Q_f 4.0` to go with "no dynamic agents", say so and I'll rerun.
2. Labels are not visible at the contact instant in the clips (same as T025), but they are visible throughout the recording.
3. Housekeeping:
   - A 640 MB upload staging copy is in `~/t027_upload/` on the host (the snap rclone can't read `/tmp`). It duplicates what is on OneDrive and can be moved to `_discarded` or removed by a human.
   - The stray `move_base_legacy_relay.py` (pid 1663454) from an older run is still in the container. Left alone.
