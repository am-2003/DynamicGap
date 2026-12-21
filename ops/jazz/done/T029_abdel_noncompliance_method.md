# T029: switch non-compliance to Abdel's method (0.3 -> 0 in libpedsim), undo T027, relaunch
Status: done (one anomaly: someone else also ran step 7; see Problems)
When: 2026-12-21 12:35-12:45 EST on jazz

## Done
1. **Stopped the sim:** `pkill -INT -f benchmark_resume:=true`, `pkill -f roslaunch`, `pkill -f il_tools/il_keep`. Nothing left
   except a stale `move_base_legacy_relay.py` (pid 434806, started Dec 14 from an old ROS session). It was there before; left alone.
   **Keep file:** `/root/share/snapshots/best_case_test_1221_v3_keep.txt` did not exist (nothing had been kept in that run),
   so there was nothing to save or move aside.
2. **Undid T027:** `cp -p agent.cpp.bak_t027 agent.cpp`. md5 `ad7ea8fc92baa88d73094a4d862e4ca8` ✔ (was `927daf96…`).
3. **Abdel's change:** `cp -p ped_agent.cpp ped_agent.cpp.bak_t029`, then line 557 of
   `pedsim_engine/3rdparty/libpedsim/src/ped_agent.cpp`:
   `(forceFactorRobot > 0.0) ? forceFactorRobot : 0.3;` -> `... : 0.0;`. Nothing else; `diff` shows that one line.
   - before (bak_t029) `5e4a81bf5e6e094af3897ffdfbb7d736`, after `248032250af5ebd4c1bebdd48984a58a`
   - patch: `/root/il_data/t029_abdel_noncompliant.patch`, copy `ops/jazz/t029/t029_abdel_noncompliant.patch`
   - pedsim_ros `git status`: only `M ped_agent.cpp` + the two untracked .bak files.
4. **`catkin build pedsim_ros`:** `All 10 packages succeeded! ... Failed: No packages failed.` The libpedsim object was rebuilt.
   **But agent.cpp was NOT recompiled.** `cp -p` restored its Nov-10 mtime, which is older than the T027 object, so make
   skipped it. The binary still contained the `PEDSIM_NONCOMPLIANT` code (strings count 2). Fix: `touch agent.cpp`
   (content/md5 unchanged), then `catkin build pedsim_ros` again: 10/10 succeeded. agent.cpp.o rebuilt 11:36:25 (container
   time, CST). The env-var string is gone from the binary (count 0). Only warning: the existing unused `WallLayerString` in wall.h.
5. **What still reacts near the robot** (code reading): Abdel's change zeroes only the sideways dodge term `robotLateral`.
   The bypass `applyExternalRobotAvoidance` still runs for a robot within 6 m (7 m once engaged) in ±100° of the ped's
   heading, and replaces normal `move()` for that tick:
   (a) **slowdown up to 25%:** `speedScale = 1 - 0.25*(6-d)/6`, i.e. 0.90·vmax at 6 m down to ~0.68·vmax at contact;
   (b) different steering: turn rate 1.40 vs 1.0 rad/s, ped/wall lateral avoidance unsmoothed (×0.22, ±0.45);
   (c) move()'s ped-ped slowdowns (head-on trigger A, following trigger B) are skipped while the bypass is active;
   (d) a ped stuck with no A* path (`pathFailIdle_`) starts moving again when the bypass engages.
   The social force ignores robots (ped_agent.cpp:226-227); robot_force is 0. So peds no longer steer around the robot,
   but they still **slow down near it (≤25%) and steer slightly differently**. Removing that would need the T027-style
   skip of the bypass call; it was not applied.
6. **ops/jazz/NONCOMPLIANCE.md rewritten:** current method, T027 reverted / T029 applied, md5s, the stale-mtime caveat,
   the switch-back steps, and the remaining reactions.
7. **Relaunch:** `DISPLAY=:1 xhost +local:root` OK. Started il_keep --loop and `start_trials.launch ... best_case_test_1221_v3.yaml
   ped_vmax:=0.25` (v3 exists; no env var) at ~12:36:45 EST. It ran (benchmark relaunch to resume mode, E [1/1]). At
   **12:37:41 EST, everything got SIGINT (roslaunch) and SIGTERM (il_keep)**; not from my session (see Problems).
   At **12:38:45-50 EST** someone else started il_keep --loop (docker exec, ppid 0) and the same launch with the same
   log redirect, which overwrote my launch log. That run is the one now going. It is the only sim, so I did not start
   another (rule 2).
8. **Verified in the running sim** (run `dgap_26-12-21_11-38-50`, stage il_crowd_v4b_030p_route_scatter_0, sim clock advancing):
   - `/pedsim_simulator/simulated_agents`: 30/30 agents `robot_ffactor: 0.0`, `vmax: 0.25`, robot_force (0,0)
   - params `/force_factor=0.0`, `/ped_vmax=0.25`, `.../default_actor_config/VMAX=0.25`; constants.py `VMAX = lp("VMAX", 0.25)` unchanged
   - `PEDSIM_NONCOMPLIANT` absent from pedsim_simulator's environ
   - Source md5s and build outputs were rechecked after the second launch: unchanged and no rebuild by anyone else, so
     the running sim uses the T029 binaries.

## Results
- agent.cpp = original `ad7ea8fc…` (T027 reverted); ped_agent.cpp = `248032250af5ebd4c1bebdd48984a58a` (T029), backup `5e4a81bf…`
- Peds are non-compliant by default (no dodge), but still slow by up to 25% near the robot (item 5)
- Running: best_case_test_1221_v3.yaml, keep file `/root/share/snapshots/best_case_test_1221_v3_keep.txt`, log
  `/root/il_data/best_case_test_1221_v3_launch.log`
- **Stop:** `docker exec il_aditya pkill -INT -f benchmark_resume:=true; docker exec il_aditya pkill -f il_tools/il_keep`
- **Revert to compliant peds** (no sim running): in `.../pedsim_engine/3rdparty/libpedsim/src`:
  `cp -p ped_agent.cpp.bak_t029 ped_agent.cpp && touch ped_agent.cpp` (md5 `5e4a81bf…`), then
  `cd /root/arena_ws && catkin build pedsim_ros`. **The `touch` is needed**, or catkin skips the file.

## Problems / needs
- **Unknown second actor:** someone killed my relaunch 55 s after it started, using exactly the step-1 stop pattern,
  then ~1 min later ran exactly the step-7 commands. Only my Claude transcript was active, and poll.sh has no kill logic.
  A VS Code dev-container session was attaching to the other container `il` at the same time. Probably Aditya by hand
  (or another agent running T029). Please confirm, so two people/agents don't drive il_aditya at once. My backups and the
  patch were not touched by them.
- My launch log was overwritten by their `>` redirect. The current log is theirs; not a problem.
- `cp -p` restores don't trigger a rebuild (old mtime). T027's restore instructions had the same flaw; NONCOMPLIANCE.md now says to `touch`.
- Stale `move_base_legacy_relay.py` (pid 434806, Dec 14) is still in the container. Harmless so far. It can be stopped
  with `docker exec il_aditya kill 434806` if wanted (not done; outside the task).
