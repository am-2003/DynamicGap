# T018: generate il_crowd_v2 (scattered pedestrians walking to random points), no sims
Status: done
When: 2026-12-18 ~17:20 on jazz

## Done
- Checked that nothing was running in `il_aditya` (no roslaunch/il_eval). I did not start, stop or restart any sim.
- Fetched `il_tools/il_crowd_scenarios` @ c6bed17. The container copy matched 228eba0 exactly (md5 98fad4bc…).
  Read the diff, which matches the task: new layout `scatter`, `--scatter-wps` (default 6), `--scatter-leg` (default 6.0 m),
  a centre preference for routes, and the map.yaml lookup now also matches `worlds/<map>/map/map.yaml`.
- Saved the old copy as `/root/il_data/to_be_deleted/il_crowd_scenarios_228eba0`, then installed c6bed17 in
  `/root/arena_ws/src/planners/dynamic_gap/il_tools/il_crowd_scenarios` (md5 464b40f3…, 775, root:root).
- Ran the generator with the exact command from the task. The map lookup worked without `--map-yaml`.
  Output is in `ops/jazz/T018_generate.log`.
- Copied the 8 PNGs and index.html from `/root/share/crowd_v2_preview` to `ops/jazz/crowd_v2_preview/` (360 KB).

## Results
| stage | peds | placed | layout | len_m | band |
|---|---|---|---|---|---|
| il_crowd_v2_050p_scatter_0 | 50 | 50 | scatter | 13.5 | 3.0 |
| il_crowd_v2_050p_scatter_1 | 50 | 50 | scatter | 15.0 | 3.0 |
| il_crowd_v2_075p_scatter_0 | 75 | 75 | scatter | 13.5 | 3.0 |
| il_crowd_v2_075p_scatter_1 | 75 | 75 | scatter | 15.0 | 3.0 |
| il_crowd_v2_100p_scatter_0 | 100 | 100 | scatter | 13.5 | 3.0 |
| il_crowd_v2_100p_scatter_1 | 100 | 100 | scatter | 15.0 | 3.0 |
| il_crowd_v2_150p_scatter_0 | 150 | 150 | scatter | 13.5 | 3.0 |
| il_crowd_v2_150p_scatter_1 | 150 | 150 | scatter | 15.0 | 3.0 |

- Checks:
  - The suite `arena_bringup/configs/benchmark/suites/il_crowd_v2.yaml` loads with **8 stages** (map gru_learn, robot rto, timeout 180, 1 episode each).
  - All 8 JSONs in `simulation-setup/worlds/gru_learn/scenarios/` parse.
  - **Every pedestrian has 6 waypoints with waypoint_mode 1.** That is 750 pedestrians, with 0 failing.
- Robot routes: variant 0 runs from (25.14, 10.77) to the goal, and variant 1 starts at (22.08, 6.63). The same route is reused for every crowd size.
- Warnings: none were printed.
- `Pedsim.VMAX` is still 0.25 (constants.py:214).
- Launch command (detached; do not run it while T017 is going):
  ```
  docker exec -d il_aditya bash -ic 'roslaunch arena_bringup start_trials.launch tm_modules:=benchmark benchmark_suite:=il_crowd_v2.yaml ped_vmax:=0.25 > /root/il_data/il_crowd_v2_dgap_launch.log 2>&1'
  ```
  Add `man_gap:=true` to drive it (MGS). To stop it: `docker exec il_aditya pkill -INT -f benchmark_resume:=true`.
  The tool itself prints the log name `il_crowd_v2_launch.log`. I changed it to `il_crowd_v2_dgap_launch.log` as the task asked.

## Problems / needs
- No problems.
- Note: the centre preference for routes applies to every layout, not only scatter. Regenerating v1 layouts with the same seed would therefore not reproduce the old il_crowd_v1 routes. This does not affect the existing v1 files.
- Note: `docker cp` installed the file as uid 1001. I ran `chown root:root` so it matches the original. In the container's dynamic_gap repo, the tool is an untracked file (`??`). I made no other changes to that repo.
