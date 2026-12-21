# T028: lighter suite best_case_test_1221_v3, then relaunch non-compliant for Aditya
Status: done (step 6 had nothing to stop: the v2 noncomp sim had already been stopped, see Results)
When: 2026-12-21 ~12:20-12:24 EST on jazz

## Done
- **Tool updated to b86ff74.**
  - The old copy (c3d0306, md5 5cf6a706…) was moved to `/root/il_data/to_be_deleted/il_crowd_scenarios_pre_b86ff74_20261221`.
  - Installed `il_tools/il_crowd_scenarios` @ b86ff74 (md5 f8f9b45d…, 775, root:root). `--help` lists `--goal-share` and `--goal-free`.
- **Generated** (gru_learn, seed 2, timeout 90, path-len 13, preview `/root/share/crowd_v4_preview`). Every ped was placed in all 7 scenarios.
  - `il_crowd_v4a`: mixed_edge, 35 peds, 3 variants, `--goal-free 3`
  - `il_crowd_v4b`: route_scatter, 30 and 35 peds, 2 variants, `--corridor 5 --goal-share 0.1 --goal-free 3`
  - Each call's preview index is saved as `index_v4a.html` / `index_v4b.html`. `index.html` shows all 7 in suite order.
- **9 `_lite` JSONs** are next to the originals in `simulation-setup/worlds/gru_learn/scenarios/`. The originals are untouched, and no `_lite` file existed before.
  - Each one drops every ped whose spawn is < 3 m from the goal, then random peds (`random.Random(0)`, popping by index) until 35 remain (40 for scatter_1).
  - Robots, static obstacles and the remaining peds' entries (names, waypoints, mode) are identical to the original, in the original order.
  - Script: `ops/jazz/best_case_v3/make_lite.py`.
- **Suite installed:** `arena_bringup/configs/benchmark/suites/best_case_test_1221_v3.yaml` (19 stages, md5 8da026c6…). No file of that name existed before. The header comment says what is in it and why.
- **Copied to `ops/jazz/best_case_v3/`:** the suite, `scenarios/` (9 lite + 7 v4 JSONs; the v4 md5s match the container) and `preview/`.
- **Relaunched:**
  - There was nothing to stop: no roslaunch, il_keep, rviz or pedsim was running, so the pkill commands were not needed.
  - No v3 keep file existed, so nothing needed moving aside.
  - `DISPLAY=:1 xhost +local:root` worked. Then I ran the task's exact `il_keep` command and the `-e PEDSIM_NONCOMPLIANT=1 ... roslaunch` command. Log: `/root/il_data/best_case_test_1221_v3_launch.log`.

## Results
**What he kept in the v2 noncomp pass:** nothing was saved.
- `/root/share/snapshots/best_case_test_1221_v2_noncomp_keep.txt` does not exist.
- The il_keep log shows it was ready with that file at 11:07 CST and received SIGTERM at 11:09:02 CST (12:09 EST), without writing anything.
- The v2 noncomp launch log ends with a full shutdown at the same time, so it looks like someone stopped it by hand.
- Before the shutdown, RViz had crashed (`[rviz-17] process has died [... exit code -11 ...]`, a segfault), after the first stage reset at about sim t=47 s.
- So he either kept nothing, or the session ended before he pressed k.

**Stages** (run order)
| # | stage | layout | peds | route m | timeout s |
|---|---|---|---|---|---|
| 1 | il_crowd_v4b_030p_route_scatter_0 | route_scatter (new) | 30 | 13.8 | 90 |
| 2 | il_crowd_v4b_030p_route_scatter_1 | route_scatter (new) | 30 | 12.6 | 90 |
| 3 | il_crowd_v4a_035p_mixed_edge_0 | mixed_edge (new) | 35 | 13.8 | 90 |
| 4 | il_crowd_v4a_035p_mixed_edge_1 | mixed_edge (new) | 35 | 12.6 | 90 |
| 5 | il_crowd_v4a_035p_mixed_edge_2 | mixed_edge (new) | 35 | 13.2 | 90 |
| 6 | il_crowd_v4b_035p_route_scatter_0 | route_scatter (new) | 35 | 13.8 | 90 |
| 7 | il_crowd_v4b_035p_route_scatter_1 | route_scatter (new) | 35 | 12.6 | 90 |
| 8 | il_dgap_fail_v2_06_lite | snapshot lite (50→35) | 35 | 10.0 | 40 |
| 9 | il_snapshots_v2_09_lite | snapshot lite | 35 | 10.0 | 40 |
| 10 | il_dgap_fail_v2_07_lite | snapshot lite | 35 | 10.0 | 40 |
| 11 | il_snapshots_v2_06_lite | snapshot lite | 35 | 10.0 | 40 |
| 12 | il_dgap_fail_v2_05_lite | snapshot lite | 35 | 10.0 | 40 |
| 13 | il_snapshots_v2_21_lite | snapshot lite | 35 | 10.0 | 40 |
| 14 | il_crowd_v1_050p_cross_0_lite | cross lite (50→35) | 35 | 13.5 | 90 |
| 15 | il_crowd_v1_050p_mixed_0_lite | mixed lite (50→35) | 35 | 12.7 | 90 |
| 16 | il_crowd_v2_075p_scatter_1_lite | scatter lite (75→40) | 40 | 15.0 | 90 |
| 17 | il_eval_v11_50ped_bottom_left | unchanged | 50 | 9.0 | 90 |
| 18 | il_eval_sg11_50ped | unchanged | 50 | 14.3 | 90 |
| 19 | il_eval_v3_50ped_bottom_left | unchanged (from il_eval_heldout_v2) | 50 | 14.3 | 90 |

- Stage 19 had a 120 s timeout in il_eval_heldout_v2. I set it to 90 s as the task asked; nothing else changed.

**Lite drops** (near goal = spawn < 3 m from goal)
| scenario | near goal dropped | random dropped | left | closest ped to robot at spawn, m | closest ped to goal at spawn, m |
|---|---|---|---|---|---|
| dgap_fail_v2_05 / 06 / 07 | 2 / 1 / 1 | 13 / 14 / 14 | 35 | 1.59 / 1.46 / 1.26 | 4.13 / 3.07 / 4.11 |
| snapshots_v2_06 / 09 / 21 | 1 / 2 / 2 | 14 / 13 / 13 | 35 | 1.65 / 1.58 / 1.37 | 3.02 / 4.41 / 4.07 |
| crowd_v1 cross_0 / mixed_0 | 3 / 7 | 12 / 8 | 35 | 3.14 / 2.98 | 3.00 / 3.05 |
| crowd_v2 075p scatter_1 | 3 | 32 | 40 | 2.75 | 3.04 |

- Every robot is ≥ 1 m from every remaining ped (the closest is 1.26 m).
- The 6 snapshot stages were already ≥ 1.26 m in the originals. These are mid-run snapshots, so peds start close to the robot.

**v4 geometry**
- The robot is ≥ 2.61 m from every ped at spawn, and every ped spawns ≥ 3.0 m from the goal.
- Share of waypoints within 3 m of the goal: v4a 2–8%, v4b 8–15%. In v3b it was 45–50%.

**Launch confirmed** (checked about 2 min after start)
- The running roslaunch is the `benchmark_resume:=true` one (PID 1796481), with `benchmark_suite:=best_case_test_1221_v3.yaml man_gap:=True ped_vmax:=0.25`.
- Its pedsim_simulator (PID 1796985) has `PEDSIM_NONCOMPLIANT=1` in `/proc/.../environ`.
- `/ped_vmax` is 0.25, and constants.py still has `VMAX = lp("VMAX", 0.25)`.
- RViz is running, `/clock` is advancing, and `/pedsim_simulator/simulated_agents` has 30 agents (stage 1).
- `il_keep` is running with keep file `/root/share/snapshots/best_case_test_1221_v3_keep.txt`. The file is not written yet.
- The tracebacks in the launch log are the usual `rospy shutdown` / master exit -15 from the first launch handing over to the resume launch, the same as in T027.

**Stop command**
```
docker exec il_aditya pkill -INT -f benchmark_resume:=true
docker exec il_aditya pgrep -af roslaunch      # wait until empty
docker exec il_aditya pkill -f il_tools/il_keep
```

## Problems / needs
- None blocking.
- The v2 noncomp RViz crashed (exit -11) before that session ended. If RViz dies again in v3 and the suite stops, that is the likely cause. Restarting the launch command resumes the suite.
- New untracked files in the container repos:
  - `il_crowd_v4a.yaml`, `il_crowd_v4b.yaml` and `best_case_test_1221_v3.yaml` (suites)
  - the 7 `il_crowd_v4*` and 9 `*_lite` JSONs (scenarios)
  - the tool update in dynamic_gap (`il_tools/il_crowd_scenarios`, already untracked)
- A scratch copy of the v4 JSONs is in the container's `/tmp/t028v4`. I left it in place rather than deleting it.
- The untracked `ops/jazz/done/T028_best_case_test_v3_lighter.log` is this run's poll log. I left it untouched.
