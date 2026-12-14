# T006: launch both snapshot suites for Aditya to drive (manual gap selection, no recording)
Status: done
When: 2026-12-13 19:15 EST on jazz

**It is up and already advancing on its own.** Started 19:13:23 EST; at 19:14:56 it was on stage 4 of 49.
Stages take about 27 s of wall time, so the run should end around 19:36 EST, whether or not anyone is driving.

Stop command: `docker exec il_aditya pkill -INT -f benchmark_resume:=true`

## Done
- Before launch: nothing running, `Pedsim.VMAX` 0.25, `projection_operator: false`.
- Created `arena_bringup/configs/benchmark/suites/il_drive_snapshots_v1.yaml`. It parses, has 49 stages that are
  equal to the two source suites in order, all with timeout 15, and every scenario file exists.
- `xhost +local:root` on `:1`, then launched detached with the task's command (no `record_il`).
- Waited for the benchmark relaunch: the RViz window is open on `:1`, the planner (`mbf_costmap_nav`) is alive, and stages 1-3 ended and moved on.
- Left it running.

## Results
- Stage order:
  - 1-40: `il_snapshots_v1_00` (first) to `il_snapshots_v1_39`
  - 41-49: `il_dgap_fail_v1_00` to `il_dgap_fail_v1_08` (last)
- Live parameters: `man_gap` true, `ped_vmax` 0.25, pedsim VMAX 0.25, `projection_operator` false.
- No rosbag or `record_il` process is running. The benchmark's own `data_recorder_node` (arena_evaluation) does run;
  the benchmark starts it itself, not this task's command.
- Logs (container): `/root/il_data/il_drive_snapshots_v1_launch.log` (first launch only) and
  `arena_bringup/configs/benchmark/logs/dgap_26-12-13_18-13-23.log` (stage progress; container clock is 1 h behind EST).

## Problems / needs
- **The first stages probably went by undriven.** To drive all 49, stop it and relaunch when seated:
  ```
  docker exec il_aditya pkill -INT -f benchmark_resume:=true
  # wait until this prints nothing:  docker exec il_aditya pgrep -af roslaunch
  docker exec -d il_aditya bash -ic 'roslaunch arena_bringup start_trials.launch man_gap:=true tm_modules:=benchmark benchmark_suite:=il_drive_snapshots_v1.yaml ped_vmax:=0.25 > /root/il_data/il_drive_snapshots_v1_launch_2.log 2>&1'
  ```
- I did not test gap selection with the mouse, only that the window is open and `man_gap` is true.
- The planner crash seen in T005 could recur, and nothing restarts the planner. If the robot stops moving for several stages, check
  `docker exec il_aditya pgrep -af mbf_costmap_nav`.
- Log errors seen: "Characters replaced when decoding message" in several nodes, and one startup traceback in
  `rosout.log` from a service request (around the `visualize_robot_model` error on `rto/robot_model`). Neither stopped the stages advancing; not investigated.
- `nvidia-smi` on the host fails with "Driver/library version mismatch" (NVML 580.196). RViz opened anyway. This usually
  means the driver was updated without a reboot; a person may want to reboot jazz when it is free.
