# T027: minimal non-compliance switch for pedsim, then launch best_case_test_1221_v2 for Aditya (MGS)

Approved by Aditya: "go ahead and run the manual testing with compliance off for now. Don't make too many changes and document
what changes you make so that it can be switched back to the original settings." Background: T026 (pedestrians always run
Tagent::applyExternalRobotAvoidance, called unconditionally in pedsim_simulator/src/element/agent.cpp:588-600).
Rules: one sim at a time; don't delete files; nothing else changed (VMAX stays 0.25, projection_operator stays false).

1. The ONE code change: in pedsim_simulator/src/element/agent.cpp, guard the applyExternalRobotAvoidance call with an
   environment variable read once (static): skip it when `PEDSIM_NONCOMPLIANT=1`. Default (variable unset) = exactly the old
   behaviour. Print one ROS_WARN at startup when non-compliant mode is ON. Nothing else in the file or elsewhere.
   - Before editing: `cp -p agent.cpp agent.cpp.bak_t027`; record md5 of the original.
   - Save `git diff` of the change (or diff against the .bak) to `/root/il_data/t027_noncompliant.patch` and to the ops repo.
2. Rebuild only what's needed (`catkin build pedsim_simulator` in il_aditya, the way the RViz patches were built). Report build output tail.
   If the build fails: restore the .bak, rebuild, report failed. Do not leave a broken build.
3. Write `~/ops_dynamicgap/ops/jazz/NONCOMPLIANCE.md`: what changed (file, lines, diff), how to turn it on (env var), how to switch
   back (a) just don't set the variable, (b) fully restore: `cp -p agent.cpp.bak_t027 agent.cpp && catkin build pedsim_simulator`
   with the md5 to check. Keep it short.
4. Launch for Aditya (stop anything running first, cleanly), detached:
   `DISPLAY=:1 xhost +local:root` on the host, then
   `docker exec -d il_aditya bash -ic 'rosrun dynamic_gap il_keep --loop --keep-file /root/share/snapshots/best_case_test_1221_v2_noncomp_keep.txt'`
   `docker exec -d -e PEDSIM_NONCOMPLIANT=1 il_aditya bash -ic 'roslaunch arena_bringup start_trials.launch man_gap:=true tm_modules:=benchmark benchmark_suite:=best_case_test_1221_v2.yaml ped_vmax:=0.25 > /root/il_data/best_case_test_1221_v2_noncomp_launch.log 2>&1'`
   Make sure the env var survives the benchmark_resume relaunch (check the relaunched pedsim_simulator's /proc/<pid>/environ).
5. Verify within the first stage: the ROS_WARN line is in the log, the pedsim_simulator process has PEDSIM_NONCOMPLIANT=1, VMAX 0.25.
   Leave it running for Aditya to drive.
6. Report: the diff, build result, evidence it is on, the revert steps, and the stop command
   (`docker exec il_aditya pkill -INT -f benchmark_resume:=true; docker exec il_aditya pkill -f il_tools/il_keep`).
