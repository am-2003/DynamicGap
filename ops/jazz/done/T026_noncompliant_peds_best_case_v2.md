# T026: run best_case_test_1221_v2 with NON-COMPLIANT pedestrians
Status: needs-human (NOT launched: force_factor_robot=0 does not make peds non-compliant in this build)
When: 2026-12-21 ~11:45 EST on jazz

## Done
- Step 1: nothing was running (`pgrep -af "roslaunch|il_keep|il_eval|rosmaster"` in il_aditya: none; container up 8 days). Nothing stopped.
- Step 2: traced how force_factor_robot is resolved (details below).
- Steps 3–5 NOT done. Nothing edited, no rosparam set, no xhost, no launch. The setting the task asks for (0) is
  already what the peds get, and pedsim's C++ turns 0 into 0.3. A "noncomp" run would match T025.

## Results: effective force_factor_robot today
- `lp()` (task_generator/constants.py:189) reads the rosparam
  `task_generator_node/configuration/pedsim/default_actor_config/FORCE_FACTOR_ROBOT` once; if it is missing it uses the fallback.
- `arena_bringup/configs/pedsim.yaml` (`FORCE_FACTOR_ROBOT: [2, 10]`, `VMAX: [0.3, 0.5]`) is **never loaded** by
  start_trials.launch (no launch file references pedsim.yaml or that namespace). The only param start_trials sets there is
  `.../default_actor_config/VMAX` from `ped_vmax`.
- No `force_factor_robot` (or any force_factor) in any of the 18 scenario JSONs this suite uses
  (simulation-setup/worlds/gru_learn/scenarios/*; peds only have model/name/pos/type/waypoint_mode/waypoints).
- So in all previous runs, pedsim_manager sent `msg.force_factor_robot = 0.0` (the constants.py fallback) for every ped.
- **But pedsim never uses 0.** `libpedsim/src/ped_agent.cpp` (built into devel libpedsim.so 2026-11-11, after the last source edit
  2026-11-10; symbol present):
  - `robotForce()` returns 0 and the classic social-force robot term is disabled ("isolated obstacle build").
  - Robot avoidance is a custom `Tagent::applyExternalRobotAvoidance()`, called **unconditionally** for every walking ped in
    `pedsim_simulator/src/element/agent.cpp:588-600`. It runs whenever the robot is within 6 m (release 7 m) and within ±100°
    of the ped's heading. It picks a passing side, steers sideways and slows the ped by up to 25% near the robot.
  - force_factor_robot only scales the sideways push: `robotStrength = (forceFactorRobot > 0.0) ? forceFactorRobot : 0.3;` (line ~556).
  - **Effective value in previous runs: 0.3** (0 sent, then replaced by the C++ fallback), with bypass steering and slowdown always on.
- `force_factor` launch arg (start_trials.launch:38/117) only goes to the rosparam `force_factor` and the benchmark relaunch args.
  Pedsim never reads it, so it does nothing here.
- VMAX untouched: `Pedsim.VMAX = lp("VMAX", 0.25)` (local edit, as before), plus `ped_vmax:=0.25` in the launch.

## Problems / needs (Aditya to decide)
None of these is inside T026's scope, so I stopped:
1. **Real non-compliance (recommended): change the C++ so the bypass can be turned off.** For example, a rosparam or env flag
   checked at agent.cpp:588 that skips `applyExternalRobotAvoidance`, or treat a negative force_factor_robot as "off".
   This needs an edit in pedsim_ros (Daniel's branch, uncommitted area) and a `catkin build pedsim pedsim_simulator` in il_aditya.
   A new task must authorise both.
2. **Weaker option, no rebuild:** set
   `task_generator_node/configuration/pedsim/default_actor_config/FORCE_FACTOR_ROBOT` to a tiny positive value (e.g. 1e-6).
   Add `<param ... FORCE_FACTOR_ROBOT type="double">` next to the VMAX one in start_trials.launch, or use
   `rosparam set` before the task generator starts. Peds then stop dodging sideways, but the bypass still replaces normal motion
   near the robot (25% slowdown, no ped-ped proximity slowdown). That is **reduced compliance**, not non-compliance.
3. To run the suite now with the same peds as T025, use the T025 command. That is not a non-compliant run.

If you approve option 1 or 2, I can do it in a follow-up task and confirm it from `/pedsim_simulator` agent forces
(`robot_ffactor` is published per agent, simulator.cpp:404).
