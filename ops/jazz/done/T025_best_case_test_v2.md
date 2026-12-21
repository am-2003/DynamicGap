# T025: new test suite best_case_test_1221_v2 for Aditya (files only, no sims)
Status: done
When: 2026-12-21 ~11:35 on jazz

## Done
- I did not start or stop any sim. The container was idle before and after (`run_campaign.sh status`: nothing running; `pgrep roslaunch|il_eval`: nothing). Nothing was deleted.
- **Tool updated to c3d0306.**
  - The old container copy was c6bed17 (md5 464b40f3…). I saved it as `/root/il_data/to_be_deleted/il_crowd_scenarios_pre_c3d0306_20261221`.
  - I installed `il_tools/il_crowd_scenarios` @ c3d0306 (md5 5cf6a706…, 775, root:root). `--help` lists `mixed_edge`, `route_scatter` and `--corridor`.
- **Generated** (gru_learn, seed 1, timeout 90, path-len 13, preview `/root/share/crowd_v3_preview`):
  - `il_crowd_v3a`: `--layouts mixed_edge --peds 50 --variants 3` → 3 scenarios plus suite `il_crowd_v3a.yaml`
  - `il_crowd_v3b`: `--layouts route_scatter --peds 40,50 --variants 2 --corridor 4` → 4 scenarios plus suite `il_crowd_v3b.yaml`
  - The second call rewrote the preview folder's `index.html`. I saved each call's index as `index_v3a.html` / `index_v3b.html` and wrote a combined `index.html` with all 7.
- **Checks passed.** Every ped was placed (50/50 ×3, 40/40 ×2, 50/50 ×2), and the robot is **≥ 2.64 m** from every ped at spawn (table below).
- **Built and installed** `best_case_test_1221_v2.yaml` in `arena_bringup/configs/benchmark/suites/`. No file of that name existed before.
  - It has 18 stages, 1 episode each, on gru_learn, with 0 static obstacles in every stage.
  - The kept stages keep their definitions from best_case_MGS_candidates_1221.
  - The header comment says what is in the suite and why.
- **Copied to `ops/jazz/best_case_v2/`:**
  - the suite
  - `scenarios/` (the 7 v3 JSONs, md5-checked against the container)
  - `preview/` (7 PNGs, `index.html`, `index_v3a.html`, `index_v3b.html`)
- Pedsim.VMAX is still 0.25 (constants.py:214).

## Results
**Kept in the refine pass**
- `/root/share/snapshots/best_case_MGS_1221_keep.txt` (written 11:25 today) lists 10 stages:
  - il_dgap_fail_v2_06, il_snapshots_v2_09, il_dgap_fail_v2_07, il_snapshots_v2_06, il_dgap_fail_v2_05, il_snapshots_v2_21
  - il_eval_v11_50ped_bottom_left, il_eval_sg11_50ped
  - il_crowd_v1_050p_cross_0, il_crowd_v2_075p_scatter_1
- No other keep file was written today. The other two keep files are from 12-13.
- il_crowd_v1_050p_mixed_0 is **not** on the keep list, although he said he liked it. The task asked for it anyway, so it is in the suite.

**Suite stages** (in run order; peds ascending, and the 75-ped stage last because of the RViz stale-circle issue)
| # | stage | layout / source | peds | route m | timeout s |
|---|---|---|---|---|---|
| 1 | il_crowd_v3b_040p_route_scatter_0 | route_scatter (new) | 40 | 12.3 | 90 |
| 2 | il_crowd_v3b_040p_route_scatter_1 | route_scatter (new) | 40 | 13.8 | 90 |
| 3 | il_dgap_fail_v2_06 | snapshot (kept) | 50 | 10.0 | 40 |
| 4 | il_snapshots_v2_09 | snapshot (kept) | 50 | 10.0 | 40 |
| 5 | il_dgap_fail_v2_07 | snapshot (kept) | 50 | 10.0 | 40 |
| 6 | il_snapshots_v2_06 | snapshot (kept) | 50 | 10.0 | 40 |
| 7 | il_dgap_fail_v2_05 | snapshot (kept) | 50 | 10.0 | 40 |
| 8 | il_snapshots_v2_21 | snapshot (kept) | 50 | 10.0 | 40 |
| 9 | il_eval_v11_50ped_bottom_left | 50ped v11 (kept) | 50 | 9.0 | 90 |
| 10 | il_eval_sg11_50ped | smartgap sc. 11 (kept) | 50 | 14.3 | 90 |
| 11 | il_crowd_v1_050p_cross_0 | cross (kept) | 50 | 13.5 | 90 |
| 12 | il_crowd_v1_050p_mixed_0 | mixed (original T016) | 50 | 12.7 | 90 |
| 13 | il_crowd_v3a_050p_mixed_edge_0 | mixed_edge (new) | 50 | 12.3 | 90 |
| 14 | il_crowd_v3a_050p_mixed_edge_1 | mixed_edge (new) | 50 | 13.8 | 90 |
| 15 | il_crowd_v3a_050p_mixed_edge_2 | mixed_edge (new) | 50 | 14.2 | 90 |
| 16 | il_crowd_v3b_050p_route_scatter_0 | route_scatter (new) | 50 | 12.3 | 90 |
| 17 | il_crowd_v3b_050p_route_scatter_1 | route_scatter (new) | 50 | 13.8 | 90 |
| 18 | il_crowd_v2_075p_scatter_1 | scatter (kept) | 75 | 15.0 | 90 |

**Geometry check** (spwn/wp ≤4 m = share of spawns/waypoints within 4 m of the start–goal segment; wp<3 m goal = share of waypoints within 3 m of the goal)
| scenario | min ped dist at spawn m | spwn ≤4 m | wp ≤4 m | wp <3 m goal |
|---|---|---|---|---|
| v1 mixed_0 (reference) | 2.98 | 100% | 98% | 9% |
| v2 075p scatter_1 (reference) | 2.75 | 21% | 26% | 3% |
| v3a mixed_edge_0 / 1 / 2 | 2.89 / 2.94 / 2.92 | 92–96% | 75–84% | 10% |
| v3b 040p route_scatter_0 / 1 | 3.44 / 3.31 | 98–100% | 99% | 50% |
| v3b 050p route_scatter_0 / 1 | 2.64 / 3.96 | 96% | 98–99% | 45–49% |

- **route_scatter does what was asked.** About 98% of waypoints are within 4 m of the route, against 26% for scatter_1, and about half are within 3 m of the goal.
  - My 50% counts every waypoint within 3 m of the goal, so it is higher than the tool's ~1/3 goal-targeted share.
- **mixed_edge** spreads peds wider than mixed_0 (the farthest is 5.5–5.8 m off the line, against 4.7 m), which matches the edge-milling groups.
- **Shared routes.** The two calls used the same seed, so route_scatter_0/1 have the same start and goal as mixed_edge_0/1. The layouts can be compared on the same route. This is noted in the suite header.

**Expected sim speed (RTF = sim s / wall s)**
- This comes from T022 (base_bc, jazz, VMAX 0.25) and T019 (DynamicGap). No stage with exactly 40 peds has been run yet.
  - **50 peds: about 0.55–0.60** (T022: 0.54–0.61 on every 50-ped stage; T019: about 0.58).
  - **40 peds: about 0.7–0.8, estimated** between the 35-ped snapshots (0.76–0.94) and the 50-ped stages.
  - **75 peds (stage 18): about 0.3** (T022: 0.28–0.31). This is the laggy one, and it is still in the suite because he kept it.
- With RViz plus manual gap selection it may be a little slower.

**Commands for Aditya** (display :1; if RViz cannot open, run `DISPLAY=:1 xhost +local:root` on the host first)
```
# 1. keep/skip service
docker exec -d il_aditya bash -ic 'rosrun dynamic_gap il_keep --loop --keep-file /root/share/snapshots/best_case_test_1221_v2_keep.txt'
# 2. launch the suite, detached, with manual gap selection (in RViz: k = keep the stage on screen, n = skip)
docker exec -d il_aditya bash -ic 'roslaunch arena_bringup start_trials.launch man_gap:=true tm_modules:=benchmark benchmark_suite:=best_case_test_1221_v2.yaml ped_vmax:=0.25 > /root/il_data/best_case_test_1221_v2_launch.log 2>&1'
# 3. stop
docker exec il_aditya pkill -INT -f benchmark_resume:=true
docker exec il_aditya pgrep -af roslaunch        # wait until this prints nothing
docker exec il_aditya pkill -f il_tools/il_keep
```
- Previews: `~/aditya_il_share/crowd_v3_preview/index.html` (on jazz) or `ops/jazz/best_case_v2/preview/index.html`.

## Problems / needs
- None blocking.
- il_crowd_v1_050p_mixed_0 is not in his keep file; il_crowd_v1_050p_cross_0 is. That may be a k/n slip, so he may want to check it. Both are in the suite.
- The 75-ped scatter_1 (stage 18) will run at RTF about 0.3. The new 40/50-ped route_scatter stages are its lighter replacements, so he can skip it with `n`.
- In arena-rosnav and simulation-setup, the new files are untracked: suites `il_crowd_v3a.yaml`, `il_crowd_v3b.yaml` and `best_case_test_1221_v2.yaml`, and the 7 `il_crowd_v3*` scenario JSONs. In dynamic_gap, `il_tools/il_crowd_scenarios` was already untracked. I made no other changes to the container repos.
