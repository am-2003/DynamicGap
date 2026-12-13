# T004: prepare the "where DynamicGap fails" environment (static analysis)
Status: done
When: 2026-12-13 17:15 EST on jazz

**Short version**
- Tools are updated and their tests pass.
- `record_il:=true` with `man_gap:=false` records everything needed except `manual_gap_sample`. Contacts can be found from geometry instead, with non-default flags.
- The "doesn't advance" bug is very probably **how the suite was launched**, not the scenarios. The episode timer dies when the launching terminal goes away. Launch detached with output to a file.

## Done
- **Step 1:** checked out the 5 files from `snapshot_tool` (`12cf9dc`); branch is still `dagger`. Older versions of the files were already staged; only `il_crowd_moments` and `test_il_snapshot.py` changed. `test_il_snapshot.py`: 14 tests, OK.
- **Steps 2 and 3:** read code, logs, CSVs and existing bags. No simulation was started and nothing else was changed.

## Results: recording plain DynamicGap
| Topic | Recorded with `man_gap:=false`? |
|---|---|
| `/pedsim_simulator/pedsim_agents_data`, `/rto/odom`, `/tf`, `/tf_static`, `/rto/scan`, resets, `episodes.csv`, `scenarios/` | yes, `il_session_recorder` does not depend on `man_gap`, and the benchmark relaunch passes `record_il` on |
| `/rto/manual_gap_sample` (`status`) | **no**, only advertised if `man_gap` or `learned_gap_scorer` is on (`Planner.cpp:261`, `externalSelectionMode()`) |

- An extra `rosbag record` would not help, because the topic does not exist in this mode. `man_gap:=true` is no substitute: the robot then follows the cursor, not DynamicGap. /rosout does not help either (`benchmarking.conf` sets ROS logging to FATAL).
- `il_crowd_moments` and `il_snapshot --bag` both handle a missing sample topic: contacts then come from pedestrian distance, the goal from `episodes.csv`.
- The default `--contact-dist 0.5` is slightly too small: robot radius 0.225 + pedestrian radius 0.3 = 0.525 m. Checked on 4 old HG-DAgger sessions with 10 STATUS_COLLIDING events: 0.5 m finds 8, **0.55 m finds all 10** plus 1 extra (10 Hz).
- The default `--min-s 1.0` also applies to contacts, so **contacts shorter than 1 s are dropped**, and the default 2 Hz sampling can miss them. Use `--fps 10 --min-s 0.05`.
- Not detected this way: wall contacts (v2/v4/v6/v8 have no static obstacles) and timeouts/getting stuck.

Record (not run). `il_bc_snapshot_v1` has v2/v4/v6/v8 x 5, but also smartgap 1/3/6/8 x 3, which is filtered out below:
```
docker exec -d il_aditya bash -ic 'roslaunch arena_bringup start_trials.launch man_gap:=false tm_modules:=benchmark benchmark_suite:=il_bc_snapshot_v1.yaml ped_vmax:=0.25 record_il:=true il_data_root:=/root/il_data il_operator:=dynamicgap_auto > /root/il_data/plain_dgap_launch.log 2>&1'
```
Then, inside the container (from `il_tools/`), on the session `/root/il_data/il_gap_selection/dgap_<date_time>_il_small_sg1_35ped`:
```
./il_crowd_moments --sessions SESSION --contact-dist 0.55 --fps 10 --min-s 0.05 --exclude-scenario 'eval|heldout|smartgap' --out /root/share/crowd_moments_dgap --make-snapshots /root/share/snapshots_dgap_fail
./il_snapshot_suite /root/share/snapshots_dgap_fail --name il_dgap_fail_v1
```
- A suite with only v2/v4/v6/v8 would save the 12 smartgap episodes (not created; outside this task).
- Don't use `~/run_il_dataset.sh` unattended: it sets `man_gap:=true`, and without a terminal it uploads without asking if `IL_DRIVE_REMOTE` is set.
- `projection_operator` is now `false` (T003), so "plain DynamicGap" here means with the safety filter off.

## Results: "does not advance at goal"
**How an episode ends** (checked every 0.5 s sim by one rospy Timer, `task_generator_node.py` `_check_task_status`):
- Goal: robot odom within `goal_radius` (1.0 m) of the **scenario file's** goal, so the moved goal is the one used. The angle tolerance is 2 pi, so it never blocks. The planner itself stops at 0.2 m.
- Timeout: more than `timeout` whole sim seconds since the reset. The stage's 15 s was applied (`task_timeout: 15.0` in both runs).
- Next stage: `reset_task()` -> `Mod_Benchmark.before_reset` -> episode limit reached -> next stage. Same map, so no relaunch.

**Scenario comparison** (`_00` vs the v2 template): same keys, types and `[x, y, yaw]` formats, 50 pedestrians. Only differences: key order, and 3 waypoints instead of 2 for agent0 (spawn point added first). No format problem found.

**What happened in the two runs on 12 Dec:**
| Run | What the files show |
|---|---|
| 16:49, `man_gap:=false` | Stage 00 ended normally and stage 01 started (16:50:14). In 01 the robot was within 1.0 m from sim 25.1 s and parked 0.11 m from the goal until sim 130 s. **Neither the goal nor the 15 s timeout fired.** |
| 16:54, `man_gap:=true` | Stage 00: within 1.0 m at sim 14.3 s (closest 0.02 m), still running at sim 31 s. Neither fired. |

So the check itself stopped; it is not a goal problem.

**Hypotheses, most likely first**
1. **The terminal went away and killed the timer (very likely).**
   - Both runs were started with `docker exec -it il_aditya bash -ic 'roslaunch ...'` (shell history). The benchmark relaunches itself detached, the first roslaunch exits, and that terminal closes with it.
   - `reset_task()` starts with `print()` calls and the timeout branch logs to the terminal. With the terminal gone these raise an error, and a rospy Timer thread ends for good on any exception.
   - Evidence: the 16:49 task generator log has `OSError: [Errno 5] Input/output error` on a terminal write at 16:50:37, and no `resetting` or `REACHED 15` after stage 01 began. The 32-episode run at 15:08 went through `run_il_dataset.sh`, which stays alive to follow the relaunch, and completed.
   - Not proven: the timer's own traceback would have gone to the dead terminal. The 16:54 log has no `Errno 5` line, only the same symptom. The terminal also outlived the first roslaunch by at least 19 s (16:49 run) and 5 s (16:54 run); I did not find out why.
   - Test: run the suite with the detached command below. Expect all 40 stages in `configs/benchmark/logs/dgap_*.log`. Starting it the old way should stall again within the first stages.
2. **Some other exception or a hang in the timer/reset (unlikely).** Test: the same run; the log file now keeps the traceback.
3. **Odom or clock subscriber died (unlikely).** Both would have to fail, and neither log shows those connections dropping. Test: during a stall, `rosnode info /task_generator_node`.
4. **40 stages on one map / short timeout (unlikely).** The 15:08 run changed stage 7 times on one map; the stall came at stage 1 or 2. Test: the same run, look for a stall at a later stage.
5. **Goal inside an obstacle: ruled out.** All 40 goals are at least 3.2 m from mapped walls and 1.7 m from static obstacles. Goal radius vs the moved goal is also ruled out (see above).

**Use this to launch the suite** (add `man_gap:=true` to drive it yourself in RViz):
```
docker exec -d il_aditya bash -ic 'roslaunch arena_bringup start_trials.launch tm_modules:=benchmark benchmark_suite:=il_snapshots_v1.yaml ped_vmax:=0.25 > /root/il_data/il_snapshots_v1_launch.log 2>&1'
# stop:  docker exec il_aditya pkill -INT -f benchmark_resume:=true
```

## Problems / needs
- **Suggested code changes (not made):** catch and log exceptions in `_check_task_status` and drop the debug `print`s in `reset_task`; change the test command printed by `il_snapshot_suite` to the detached form; set the `il_crowd_moments` contact defaults to 0.55 m with no 1 s minimum.
- **Next:** one short run of `il_snapshots_v1` with the detached command to confirm hypothesis 1, once jazz is free. Then the plain-DynamicGap recording. Neither command has been run yet.
- RViz crashed (exit code -11) in both 12 Dec runs, at 16:51:55 and 16:55:04, after the stalls. It does not explain them.
