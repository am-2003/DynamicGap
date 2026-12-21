# T027: minimal non-compliance switch for pedsim, then launch best_case_test_1221_v2 (noncomp)
Status: done (one check not possible: the ROS_WARN is hidden by the launch's rosconsole config, see Problems)
When: 2026-12-21 ~11:55-12:05 EST on jazz

## Done
- Pre-check: no campaign, roslaunch, il_eval or il_keep was running. The pedsim_ros working tree was clean (commit 8459005).
- `cp -p agent.cpp agent.cpp.bak_t027`. Original md5 `ad7ea8fc92baa88d73094a4d862e4ca8`, patched md5 `927daf961f1f5e635503d6d522e17e0f`.
- Made the one change in `pedsim_simulator/src/element/agent.cpp` (`Agent::move`), with nothing else touched:
```diff
 void Agent::move(double h) {
+  // T027: PEDSIM_NONCOMPLIANT=1 -> pedestrians skip applyExternalRobotAvoidance (default: unchanged)
+  static const bool kNonCompliant = [] {
+    const char* e = std::getenv("PEDSIM_NONCOMPLIANT");
+    const bool on = e != nullptr && std::string(e) == "1";
+    if (on) ROS_WARN("PEDSIM_NONCOMPLIANT=1: non-compliant pedestrians, applyExternalRobotAvoidance disabled");
+    return on;
+  }();
@@ -585,12 +592,12 @@
-      if (SCENE.robot != nullptr && SCENE.robot != this) {
+      if (!kNonCompliant && SCENE.robot != nullptr && SCENE.robot != this) {
...
-      if (!robotAvoidanceApplied) {
+      if (!kNonCompliant && !robotAvoidanceApplied) {
```
  The full patch is at `/root/il_data/t027_noncompliant.patch` and `ops/jazz/t027/t027_noncompliant.patch`.
- `catkin build pedsim_simulator` succeeded: `[build] Failed: No packages failed. Runtime: 5.8 seconds`, EXIT=0. The only warning was the old
  `wall.h:44 WallLayerString defined but not used`. The new binary (`devel/.private/pedsim_simulator/lib/pedsim_simulator/pedsim_simulator`)
  contains the new warning string.
- Wrote `ops/jazz/NONCOMPLIANCE.md` (what changed, how to turn it on, how to revert, md5s).
- `DISPLAY=:1 xhost +local:root` worked. Started `il_keep --loop --keep-file /root/share/snapshots/best_case_test_1221_v2_noncomp_keep.txt`
  and `docker exec -d -e PEDSIM_NONCOMPLIANT=1 ... roslaunch arena_bringup start_trials.launch man_gap:=true tm_modules:=benchmark benchmark_suite:=best_case_test_1221_v2.yaml ped_vmax:=0.25`
  (log `/root/il_data/best_case_test_1221_v2_noncomp_launch.log`). Both are left running for Aditya to drive.

## Results
- The variable survived the relaunch. The running roslaunch is the `benchmark_resume:=true` one (PID 1774502), and its
  pedsim_simulator (PID 1775004, the rebuilt binary) has `PEDSIM_NONCOMPLIANT=1` in `/proc/1775004/environ`.
- VMAX: `/ped_vmax = 0.25`, `/task_generator_node/configuration/pedsim/default_actor_config/VMAX = 0.25`, and constants.py `VMAX = lp("VMAX", 0.25)`.
  Nothing else changed: no projection_operator change.
- The sim is running: pedsim is not paused, there are pedestrians on `/pedsim_simulator/simulated_agents`, their positions change over time, and /clock is advancing.
- **Stop command:** `docker exec il_aditya pkill -INT -f benchmark_resume:=true; docker exec il_aditya pkill -f il_tools/il_keep`
- **Revert:** (a) launch without `-e PEDSIM_NONCOMPLIANT=1` (no rebuild needed), or (b) in `.../pedsim_simulator/src/element/`:
  `cp -p agent.cpp.bak_t027 agent.cpp` (md5 must be `ad7ea8fc92baa88d73094a4d862e4ca8`), then `cd /root/arena_ws && catkin build pedsim_simulator`.

## Problems / needs
- The ROS_WARN line is NOT in any log, and it can't be with this launch. `start_trials.launch` sets
  `ROSCONSOLE_CONFIG_FILE=/root/arena_ws/src/arena/arena-rosnav/arena_bringup/params/benchmarking.conf`, which contains only
  `log4j.logger.ros=FATAL`, so every C++ ROS_WARN/INFO is hidden. No pedsim ROS output reaches the launch log or rosout.log.
  The mode is confirmed instead by the process environment plus the rebuilt binary; the code path depends only on that variable.
  I did not change the code or config to make the warning visible because that is outside T027. If a visible marker is wanted,
  a follow-up could change the ROS_WARN to an `fprintf(stderr, ...)`, which bypasses rosconsole.
- Aditya: it is worth confirming by eye in RViz that pedestrians no longer give way to the robot (I can't drive the robot).
- `/rto/data_recorder_node` logs `RosMsgUnicodeErrors` (decoding pedsim_msgs/AgentStates). This looks unrelated to T027; it also shows on a plain `rostopic echo`.
- There is a leftover untracked `ops/jazz/done/T027_noncompliant_switch_and_launch.log` in the ops clone (probably the poll.sh log). I left it untouched.
