# T036: Ewan replication, 50ped_daniel only (follow-up to T035)
Status: done
When: 2026-12-22 21:57 – 23:58 EST on jazz

## Done
1. **Read T035's report.** T035 did not run these 10 files. It ran `0_50ped_middle_start_v2..v11.json` and airport_lanes, so step 2 applied.
   - T035 was still running at 21:57 (episode 21 of 75). I started nothing until it exited.
   - T035 finished cleanly at 22:43 EST: 50 daniel_v* episodes + 25 airport episodes, in `/root/il_data/ewan_replicate_1222/`. It has not been scored; that was not part of this task.
2. **Files and md5s on jazz.** Location: `simulation-setup/worlds/gru_learn/scenarios/`. All are clean in git (no local diff). All come from commit 7022299, 2026-05-17, abdelzaro, "added dean's gru density envs he called smartgaps".

   | file | md5 | robot start → goal |
   |---|---|---|
   | 0.json | 7a12db20a6962a759d8016f3e7ec5407 | (1.5,2)→(30,2) |
   | 1.json | 09daee92e064facc0519e64fe6c64181 | (1.5,2)→(30,7) |
   | 2.json | add2c3a074c57d46d1f33b4b8de21c07 | (1.5,2)→(30,12) |
   | 3.json | c77da548eaaca9f9745155a7313ae30b | (1.5,2)→(30,17) |
   | 4.json | 3b9fb369662d7e318733109a8d7da2db | (1.5,2)→(30,22) |
   | 5.json | 48b3db4b8954e48a281ab583eba0ecf2 | (1.5,7)→(30,2) |
   | 6.json | d14d04cb911f6fadf3f8344bda4aef61 | (1.5,7)→(30,7) |
   | 7.json | 8ad61a3884847abfee3fc843dc63f5eb | (1.5,7)→(30,12) |
   | 8.json | 8c3667b14694b06a77fb76e9930bf000 | (1.5,7)→(30,17) |
   | 9.json | 669daa4b56873d5ac1e1f81f8b541d1b | (1.5,7)→(30,22) |

   - **Each file has only 15 peds, not 50.** There are no static obstacles. Ped keys are model/name/pos/type/waypoint_mode/waypoints (no force_factor or vmax). The closest ped to the robot start is 3.5–8.5 m away.
   - The source suite `50ped_daniel_0-9.yaml` has md5 bbbed2fad694655bc46861aee735abe5. It came from commit 3bf9811d7 (2026-11-03, Udog-ILLINOIS, "Snapshot of uncommitted benchmark configs"). Its episodes are 0,1,1,1,1,1,1,1,1,2 and it sets no timeout.
3. **Suite** `arena_bringup/configs/benchmark/suites/ewan_daniel_1222.yaml`.
   - Created with O_EXCL; no file existed before. md5 78758ce3f3717c010ba6779f497498b1.
   - Contents: the 10 `gru_learn_scenario_*` stages copied unchanged, with `episodes: 5` each. 50 episodes in total. The timeout is the default 180 s.
   - Copy at `ops/jazz/t036/ewan_daniel_1222.yaml`.
4. **Run.**
   - Pre-checks:
     - Nothing was running.
     - `xhost +local:root` on :1 OK.
     - `constants.py:214 VMAX = lp("VMAX", 0.25)`.
     - `ped_agent.cpp` md5 2480322…, the T029 patch.
   - Launched at 22:44:50 EST with the T035 command, using `benchmark_suite:=ewan_daniel_1222.yaml il_data_root:=/root/il_data/ewan_daniel_1222`. Log: `/root/il_data/ewan_daniel_1222_launch.log`.
   - Relaunch args: `local_planner:=dgap man_gap:=False ped_vmax:=0.25 record_il:=true il_operator:=dynamicgap_auto timeout:=180.0`.
   - rosparams and agents:
     - `/ped_vmax` 0.25 and `/force_factor` 0.0.
     - Agents: 15/15 with `robot_ffactor: 0.0` and `vmax 0.25`.
     - `/rto/move_base_flex/DynamicGapPlannerROS/holonomic` is true.
   - The only `died` lines are the rosmaster shutdown before the relaunch, as in T035.
   - Early pace was about 44 s per episode. The run finished cleanly at 23:54 EST (50/50 episodes).
5. **Scored** with the T016 contacts scorer (`ops/silverbolt/t016/score_positions_v2_contacts.py`). A collision is a ped centre within 0.55 m of the robot. GOAL means the robot ended within 1.1 m of the goal.

## Results
Session: `/root/il_data/ewan_daniel_1222/il_gap_selection/dgap_26-12-22_21-44-55_gru_learn_scenario_0/`. The empty sibling `2026-12-22_21-44-52/` is from the launch before the relaunch. Scores are at `ops/jazz/t036/score.csv` and `score_contacts.csv`; copies are in `/root/il_data/ewan_daniel_1222/score_t036/`.

| stage | eps | collision eps | goals | timeouts | notes |
|---|---|---|---|---|---|
| gru_learn_scenario_0 | 5 | 0 | 5 | 0 | |
| gru_learn_scenario_1 | 5 | 0 | 5 | 0 | |
| gru_learn_scenario_2 | 5 | 0 | 5 | 0 | |
| gru_learn_scenario_3 | 5 | 0 | 5 | 0 | |
| gru_learn_scenario_4 | 5 | 0 | 5 | 0 | |
| gru_learn_scenario_5 | 5 | 0 | 5 | 0 | |
| gru_learn_scenario_6 | 5 | 4 | 1 | 4 | contact at ~12.4 s, min 0.06 m, then stuck 15.2 m from goal |
| gru_learn_scenario_7 | 5 | 5 | 0 | 5 | contact at ~32 s, min 0.07 m, then stuck 10.2 m from goal |
| gru_learn_scenario_8 | 5 | 0 | 0 | 5 | no contact, stuck 5.24 m from goal (min ped 0.97 m) |
| gru_learn_scenario_9 | 5 | 5 | 5 | 0 | 2 contacts per episode at ~27 s, min 0.15 m, still reached goal |
| **total** | **50** | **14 (28.0%)** | **36 (72%)** | **14 (28%)** | collision-free success 31/50 (62%) |

- **Collision rate 28.0%, against Ewan's 29.6% (force factor 0.3) and 37.6% ("0.0").** That is close to his 0.3 figure, but the setups differ (see notes).
- Episodes within a stage are almost identical, because each stage uses one fixed seed. Episodes 35–39, for example, match to 0.01 m. So the run effectively has 10 independent outcomes, not 50.
- Ewan's 250 attempts at 25 per variant would probably repeat the same pattern.

**Setup notes:**
- **Force factor:** jazz has the T029 patch, so force factor 0.0 really is 0.0. sunstreaker does not have it, so there 0.0 becomes 0.3, as in Ewan's June code.
- **Holonomic:** both PCs have `holonomic: true`. Ewan had false.

## Problems / needs
- **Check the ped count.** jazz's `0..9.json` have 15 peds each, not the 50 the suite name suggests.
  - Aditya: compare the md5s above with sunstreaker. If sunstreaker's files have 50 peds, the two PCs are running different environments.
  - If both have 15, then "50ped_daniel" (0-9) is not a 50-ped set at all; these are Dean's "smartgaps" density envs from May.
- In stages 6 and 7 a ped ends up on top of the robot (0.06 m), and the robot then never moves again until the timeout.
  - This looks like the non-compliant-ped (ff 0.0) pinning seen before, not a planner choice.
  - sunstreaker (effective 0.3) may behave differently here.
- Stage 8 times out with no contact; the robot stalls 5.24 m from the goal.
- Nothing is running on jazz now. Nothing was deleted or overwritten. The only files written in the container are the new suite, `/root/il_data/ewan_daniel_1222/` and its log.
