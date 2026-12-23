# T035: replicate Ewan's summer DynamicGap result (50ped_daniel + airport_lanes, vmax 0.25)
Status: partially-done. Steps 1–4 are done and the run is in progress. Step 5 (scoring) is left for a later task. airport_lanes has only 5 of its 10 variants (see Problems).
When: 2026-12-22 21:25–21:50 EST on jazz

## Done
1. **Found Ewan's environments.** Read only.
   - Suites in `arena-rosnav/arena_bringup/configs/benchmark/suites/`:
     - `50ped_daniel.yaml`: commit 281d93d3e, 2026-05-29, Abdel, "added daniel env with 50 peds to test manual gap selection". Only `0_50ped_middle_start_v6` is uncommented. v2–v11 and 0–24.json are commented out.
     - `50ped_daniel_0-9.yaml` and `50ped_daniel_2.yaml` (map gru_learn_2, default.json) are siblings.
     - `airport_lanes.yaml`: commit 9809baa2c, 2026-06-13, Udog-ILLINOIS. The commit message says "Does not include airport_49_1-10 yaml files... Will likely not compile or fail if ran". It lists `airport_49_1..10.json` on `map_empty` with 3 episodes each.
     - Neither suite has a timeout or a force factor.
   - **50ped_daniel = `simulation-setup/worlds/gru_learn/scenarios/0_50ped_middle_start_v2..v11.json`.** Yes, these are the variants. Commit 8cb227b (2026-05-17) says "daniel's envs ... his files are 50ped_middle_start_v ..." and moved them into gru_learn.
     - Each variant: map gru_learn, 50 peds, 2 waypoints per ped, no static obstacles.
     - Ped keys are only model/name/pos/type/waypoint_mode/waypoints. There is no force_factor or vmax in any of them.
     - Start → goal: v2 (15,12)→(28,5); v3 (14.2,13.4)→(2,5.9); v4 (13.3,10)→(25.6,18); v5 (13.1,11.2)→(26.1,4.2); v6 (15.6,13.6)→(5,3.3); v7 (13.4,11.8)→(27.1,3.4); v8 (14.4,9.6)→(3,20); v9 (9,13.1)→(24.4,6.8); v10 (15.6,11)→(25.3,4); v11 (14.7,13.4)→(7.7,7.7).
   - **The files changed after June.** Commit 7f23691 (2026-07-12, "ankit improved the 50ped daniel env so robot doesnt spawn on top of people") moved 0–7 peds per variant. Robot start/goal are unchanged.
     - Ewan's June files (7f23691^) had peds spawning close to the robot start. Closest ped: **v10 0.41 m, v11 0.40 m, v7 0.78 m**; v2 1.00 m; the others ≥1.08 m.
     - With the 0.55 m rule, v10 and v11 would score a collision at t=0 in every June episode. That alone is 2 of 10 variants, i.e. about 20% of 50ped_daniel episodes.
     - Today's files have every ped ≥1.24 m from the start. **I ran today's files.**
     - The other 50ped files (`*_fg*`, `0_50ped_middle_start.json` with 40 peds) are later IL derivatives, not Ewan's.
   - **airport_lanes = `simulation-setup/worlds/map_empty/scenarios/airport_49.json, airport_49_2..5.json`** (49 peds in lanes, 2 waypoints each).
     - airport_49 is commit 93994c6 (2026-05-19, Dccai). _2.._5 are commit 0a913b0 (2026-06-05). Identical copies exist in map_empty_{20_ped,modified,training_vel_gru}.
     - **`airport_49_1` and `airport_49_6..10` exist nowhere.** I checked the container, the git history (all refs), and fresh clones of ivaROS/arena-simulation-setup and Udog-ILLINOIS/arena-simulation-setup.
     - I used `airport_49.json` in place of `_1`.
     - Start → goal: _1 (11,19)→(20,5); _2 (25,19)→(11,5); _3 (11,19)→(3,19); _4 (11,19)→(9,3); _5 (15,15)→(2,2).
     - **airport_49_5 spawns ped `agent3c` exactly on the robot start (15,15), 0.00 m**, with others at (14,15) and (16,15). Every episode there starts in a collision. I kept it as Ewan's env.
   - ivaROS/DynamicGap `manual_gap_selection` (1a60bc5, 2026-06-16, Ewan) contains no suites or scenarios, only maps/campus_maps and planner code.
2. **Pedsim force factor then vs now.**
   - `git log -L`/`-G` on `libpedsim/src/ped_agent.cpp`: the line `double robotStrength = (forceFactorRobot > 0.0) ? forceFactorRobot : 0.3;` was added with the whole robot-bypass logic in **86a555d (2026-06-03 22:17, abdelzaro, "Fixed robot compliance and moved logic to ped_agent.cpp file")**. The same line is in 715e3e6 (2026-06-03 22:42, danielxu, origin/dan). It is unchanged in every later commit. HEAD of `global_path_custom_ped` (8459005, 2026-06-21) still has `: 0.3`.
   - So in any run from after 3 June on this pedsim, Ewan's "force factor 0.0" was replaced by 0.3. His 0.0 and 0.3 runs had the same effective strength, which explains "no difference".
     - Caveat: if a run was before 3 June or on another pedsim branch, this robot term did not exist in that form. I cannot tell the date of Ewan's runs from here.
   - jazz still has the T029 patch: working tree `: 0.0`, md5 `248032250af5ebd4c1bebdd48984a58a` (backup `.bak_t029` = 5e4a81bf…). I kept it. In the running sim, `/pedsim_simulator/simulated_agents` shows 50/50 `robot_ffactor: 0.0`. So this run uses **non-compliant peds (no dodge, but still ≤25% slowdown near the robot, see T029)**. That is not Ewan's effective 0.3.
3. **Suite** `arena_bringup/configs/benchmark/suites/ewan_replicate_1222.yaml`.
   - Created with O_EXCL; there was no file before. md5 `79630202adb8dc728855feea92ee4945`. Copy at `ops/jazz/t035/ewan_replicate_1222.yaml`.
   - 15 stages × 5 episodes = **75 episodes**: `ewan_50ped_daniel_v2..v11` (gru_learn) and `ewan_airport_lanes_1..5` (map_empty), timeout 180 s.
4. **Run DynamicGap.**
   - Pre-checks:
     - Nothing was running (pgrep roslaunch/rosmaster/il_eval/il_pick/il_keep: none; campaign status idle).
     - `xhost +local:root` on :1 OK.
     - `constants.py:214 VMAX = lp("VMAX", 0.25)`.
     - `dgap_local_planner_params.yaml: projection_operator: false`.
     - dynamic_gap on `mgs_bc` @ 4734b48.
   - Launched at 21:36:09 EST with the task's exact command (`docker exec -d`), log `/root/il_data/ewan_replicate_1222_launch.log`.
   - The benchmark relaunch shows `local_planner:=dgap man_gap:=False ped_vmax:=0.25 record_il:=true il_operator:=dynamicgap_auto`.
   - rosparams: `/ped_vmax` 0.25, `/task_generator_node/configuration/pedsim/default_actor_config/VMAX` 0.25, `/force_factor` 0.0. Agents: 50/50 `vmax 0.25`.
   - Watched 10 min: 10 episodes done by 21:45 (v2 ×5, v3 ×5; sim time 301 s). mbf_costmap_nav is alive, and there are no `died` lines after the relaunch.
   - The REQUIRED-process/master/XmlRpc errors in the log come from the first launch shutting down for the benchmark relaunch, as in earlier runs.
   - **ETA: about 75–85 min total, so it should finish around 22:50–23:00 EST.** It is still running; I left it running.

## Results
- Session: `/root/il_data/ewan_replicate_1222/il_gap_selection/dgap_26-12-22_20-36-14_ewan_50ped_daniel_v2/` (container clock CST). It has `episodes.csv` and `session_0.bag.active` (still recording).
  - The empty sibling folder `2026-12-22_20-36-11/` is from the pre-relaunch launch: header-only episodes.csv.
- Scoring (step 5) has not been done yet because the run is in progress.
  - `/root/il_data/video_kept_v2/score_positions.py` exists on jazz.
  - The T016 contacts scorer is not in jazz's container; it is in this clone at `ops/silverbolt/t016/score_positions_v2_contacts.py`.
  - Next step: score per stage (episodes, collision episodes at ≤0.55 m centre distance, goal, timeout).
  - Expect `ewan_airport_lanes_5` to show a contact at t≈0 in all 5 episodes, from the spawn overlap.

## Problems / needs
- **needs-human (Ewan/Abdel): airport_lanes variants `airport_49_1` and `airport_49_6..10` are missing.** The suite's own commit says they were never added. Please ask Ewan for the 10 airport_lanes JSONs he actually ran, and for his June 50ped_daniel files.
  - Today's daniel files are Ankit's July version. Ewan's June versions had peds spawning 0.40–0.41 m from the robot in v10/v11. That could account for about 20 points of his 28–32% collision rate.
- The force factor differs from Ewan's. His was effectively 0.3 (fallback); jazz now runs 0.0 (T029 patch, kept as the task asked).
  - For a like-for-like replication, revert T029 for the run (see NONCOMPLIANCE.md: `cp -p ped_agent.cpp.bak_t029 ped_agent.cpp && touch ped_agent.cpp && catkin build pedsim_ros`). That needs a task.
  - sunstreaker presumably has the 0.3 fallback, so the two PCs' results will differ on this point.
- airport_49_5 places a ped on the robot start. Collisions there are an env artifact, not planner failures. I recommend excluding or fixing it before the 25-per-variant round.
- Stale processes in il_aditya, left alone:
  - 3 old `rviz __name:=rviz_recording` (pids 1887281, 1898113, 1909525)
  - `move_base_legacy_relay.py` pid 434806 (since Dec 14)
  - `Xvfb :95` (T034)
- To stop the run: `docker exec il_aditya pkill -INT -f benchmark_resume:=true; docker exec il_aditya pkill -f roslaunch`.
