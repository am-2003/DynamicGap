# T026: run best_case_test_1221_v2 with NON-COMPLIANT pedestrians (Aditya drives MGS)

Approved by Aditya: "i want to run with the new suite, with pedestrian non compliance." He is at jazz and will drive (man_gap)
and press k/n. Start the run for him; do not stop it afterwards. Don't delete files.

Non-compliance = pedestrians do not react to / avoid the robot. In arena-rosnav this is the pedsim robot force factor:
`task_generator/task_generator/constants.py` has `FORCE_FACTOR_ROBOT = lp("FORCE_FACTOR_ROBOT", 0.0)`,
`arena_bringup/configs/pedsim.yaml` has `FORCE_FACTOR_ROBOT: [2, 10]`, and pedsim_manager.py sends
`msg.force_factor_robot` per agent (a scenario obstacle's `extra.force_factor_robot` can override it).

1. Make sure nothing runs (`pgrep -af "roslaunch|il_keep"`); if something does, stop it cleanly
   (`pkill -INT -f benchmark_resume:=true`, then `pkill -f il_tools/il_keep`; Aditya asked to restart).
2. Work out what force_factor_robot the peds actually get today (how lp() resolves: rosparam vs pedsim.yaml vs default;
   whether the scenario JSONs carry extra.force_factor_robot). Report the effective value in our previous runs.
3. Set it to 0 for this run in the least invasive way (a launch arg / rosparam if lp reads one; otherwise edit the value with a
   .bak_t026 backup, exactly like the VMAX change in T016). Don't touch VMAX (must stay 0.25) or projection_operator.
4. Launch, detached:
   `DISPLAY=:1 xhost +local:root` (host), then
   `docker exec -d il_aditya bash -ic 'rosrun dynamic_gap il_keep --loop --keep-file /root/share/snapshots/best_case_test_1221_v2_noncomp_keep.txt'`
   `docker exec -d il_aditya bash -ic 'roslaunch arena_bringup start_trials.launch man_gap:=true tm_modules:=benchmark benchmark_suite:=best_case_test_1221_v2.yaml ped_vmax:=0.25 <non-compliance arg if any> > /root/il_data/best_case_test_1221_v2_noncomp_launch.log 2>&1'`
5. Within 1 min of the first stage: confirm from the running sim that agents' force_factor_robot is 0 (rosparam / the
   /pedsim_simulator spawn messages / pedsim_agents topics) and VMAX 0.25. If you cannot confirm it, say so clearly.
6. Leave it running. Report: how non-compliance was set, the evidence it is 0, how to undo it (restore command), and the stop command.
