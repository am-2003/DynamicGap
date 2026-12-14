# T006: launch both snapshot suites for Aditya to drive (manual gap selection, NO recording)

Aditya wants to drive both `il_snapshots_v1` (his 40 manual snapshots) and `il_dgap_fail_v1` (9 automatic).
One sim at a time, so put them in one suite.

1. Check nothing is running (rule 2) and Pedsim.VMAX 0.25 / projection_operator false.
2. Create `arena_bringup/configs/benchmark/suites/il_drive_snapshots_v1.yaml`: a header comment
   ("Aditya drives: il_snapshots_v1 (40 manual snapshots) then il_dgap_fail_v1 (9 from plain DynamicGap);
   manual gap selection, no recording") followed by all stages of il_snapshots_v1.yaml and then all stages
   of il_dgap_fail_v1.yaml, unchanged (same names, files, timeouts 15). Check it parses and has 49 stages.
3. `DISPLAY=:1 xhost +local:root`, then launch DETACHED, no record_il:
   `docker exec -d il_aditya bash -ic 'roslaunch arena_bringup start_trials.launch man_gap:=true tm_modules:=benchmark benchmark_suite:=il_drive_snapshots_v1.yaml ped_vmax:=0.25 > /root/il_data/il_drive_snapshots_v1_launch.log 2>&1'`
4. Wait until RViz has reopened after the benchmark relaunch and the first stage has started
   (task generator log / episodes). Then finish the task immediately (do not wait for the run):
   Aditya drives it now. Do not stop it.
5. Report: that it is up, the stage order (first and last stage names), and the stop command
   `docker exec il_aditya pkill -INT -f benchmark_resume:=true`.
