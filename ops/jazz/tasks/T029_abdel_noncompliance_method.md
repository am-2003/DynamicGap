# T029: switch non-compliance to Abdel's method (0.3 -> 0 in libpedsim), undo T027's env-var flag, relaunch

Aditya: Abdel specified the method, "stick to that one for now". Abdel: "the way the 0.3 is specified is ugly, but if you change it
to 0 they should become non compliant", and "make sure you catkin build pedsim_ros".
Rules: don't delete files; document every change so it can be switched back; VMAX stays 0.25; nothing else changed.

1. Stop the running sim cleanly (pkill -INT -f benchmark_resume:=true; pkill -f roslaunch; pkill -f il_tools/il_keep; check nothing left).
   Save the current keep file /root/share/snapshots/best_case_test_1221_v3_keep.txt contents in the report (move it aside, don't delete).
2. Undo T027: `cp -p agent.cpp.bak_t027 agent.cpp` in pedsim_simulator/src/element/; md5 must be ad7ea8fc92baa88d73094a4d862e4ca8.
3. Abdel's change: in libpedsim/src/ped_agent.cpp (around line 556) `robotStrength = (forceFactorRobot > 0.0) ? forceFactorRobot : 0.3;`
   -> fallback 0.0. `cp -p ped_agent.cpp ped_agent.cpp.bak_t029` first; record both md5s; save the diff to ops/jazz/t029/.
   Nothing else.
4. `cd /root/arena_ws && catkin build pedsim_ros` (the whole pedsim_ros metapackage, as Abdel said). Report the build tail.
   If it fails: restore both .bak files, rebuild, report failed.
5. Note: our launches already send force_factor_robot 0 (constants.py fallback, pedsim.yaml not loaded, T026), so after this change
   pedestrians are non-compliant BY DEFAULT in every run, no flag needed. Check whether anything else still makes peds react near the
   robot (the bypass's slowdown, T026 said up to 25%): read the code and say exactly what remains.
6. Update ops/jazz/NONCOMPLIANCE.md: current method (Abdel's), the two file changes (T027 reverted, T029 applied), md5s, and how to
   switch back to compliant peds (restore ped_agent.cpp.bak_t029 + catkin build pedsim_ros).
7. Relaunch for Aditya WITHOUT the env var:
   `DISPLAY=:1 xhost +local:root`
   `docker exec -d il_aditya bash -ic 'rosrun dynamic_gap il_keep --loop --keep-file /root/share/snapshots/best_case_test_1221_v3_keep.txt'`
   `docker exec -d il_aditya bash -ic 'roslaunch arena_bringup start_trials.launch man_gap:=true tm_modules:=benchmark benchmark_suite:=best_case_test_1221_v3.yaml ped_vmax:=0.25 > /root/il_data/best_case_test_1221_v3_launch.log 2>&1'`
   (if best_case_test_1221_v3.yaml doesn't exist yet because T028 failed, use best_case_test_1221_v2.yaml and say so)
8. Verify in the running sim: /pedsim_simulator agent states show robot_ffactor 0 (simulator.cpp publishes it per agent), VMAX 0.25.
   Leave it running. Report: changes + md5s, build result, evidence, what still reacts (if anything), revert steps, stop command.
