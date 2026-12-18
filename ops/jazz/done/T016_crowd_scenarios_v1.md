# T016: generate the open-space crowd suite il_crowd_v1 (no sims)
Status: done
When: 2026-12-18 13:47 on jazz

## Done
- Checked nothing was running first (campaign status idle, no `roslaunch|il_eval` in il_aditya). Did not start or stop any sim.
- Downloaded `il_tools/il_crowd_scenarios` @ 228eba0 (403 lines; read it first: it only reads the map and writes scenario JSON, suite YAML and previews). `docker cp` to `/root/arena_ws/src/planners/dynamic_gap/il_tools/il_crowd_scenarios`, chmod +x, chown root:root (like il_keep). dynamic_gap git checkout not touched (the file shows up as untracked).
- Map: **gru_learn**. il_kept_v2 (14/14 stages), il_snapshots_v2 (40/40, and the scenarios I checked have 50 peds), il_dataset_small_v1, il_aditya_ewan_dagger, 50ped_daniel all use gru_learn. Note: the eval suites (il_eval_heldout_*, il_eval_*_shelves_*, il_eval_v*_50ped_*) use gru_learn too. "Shelves" and the eval regions come from the scenario files, not a separate map, so gru_learn is not a shelves map or an eval-only map.
- Dry run: the default map finder failed with `map.yaml for map 'gru_learn' not found under /root/arena_ws/src (use --map-yaml)`. The file is at `.../worlds/gru_learn/map/map.yaml`, and the finder expects `.../gru_learn/map.yaml`. I re-ran with the tool's own `--map-yaml /root/arena_ws/src/arena/simulation-setup/worlds/gru_learn/map/map.yaml`, and every other argument was as in the task. It found open start-goal lines on the first try with the default `--band 3`, so I did not need the `--band 2` or `--path-len 12` fallbacks. I looked at the previews and they look as intended.
- Real run: same arguments without `--dry-run`. il_crowd_v1 did not exist before, so nothing was overwritten. rc=0.
- Checks: the suite YAML loads with **16** stages. All 16 scenario JSONs parse, and each one's dynamic-obstacle count equals the "placed" column below. All use map gru_learn with timeout 180.
- Copied 16 PNGs and index.html to `ops/jazz/crowd_v1_preview/` (1.2 MB).

## Results
- gru_learn map: 626x481 px at 0.05 m, which is **31.3 x 24.1 m**. The free interior bounding box is **30.5 x 23.1 m** (695 m² free, 92% of cells), origin (0,0).
- Printed table (stages ordered by placed count):
```
stage                               peds placed layout     len_m  band
il_crowd_v1_050p_cross_0              50     50 cross       13.5   3.0
il_crowd_v1_050p_oncoming_0           50     50 oncoming    15.0   3.0
il_crowd_v1_050p_cluster_0            50     50 cluster     14.6   3.0
il_crowd_v1_050p_mixed_0              50     50 mixed       12.7   3.0
il_crowd_v1_075p_cross_0              75     75 cross       13.5   3.0
il_crowd_v1_075p_oncoming_0           75     75 oncoming    15.0   3.0
il_crowd_v1_075p_cluster_0            75     75 cluster     14.6   3.0
il_crowd_v1_075p_mixed_0              75     75 mixed       12.7   3.0
il_crowd_v1_100p_cluster_0           100     83 cluster     14.6   3.0
il_crowd_v1_100p_oncoming_0          100     99 oncoming    15.0   3.0
il_crowd_v1_100p_cross_0             100    100 cross       13.5   3.0
il_crowd_v1_100p_mixed_0             100    100 mixed       12.7   3.0
il_crowd_v1_150p_cluster_0           150    126 cluster     14.6   3.0
il_crowd_v1_150p_oncoming_0          150    135 oncoming    15.0   3.0
il_crowd_v1_150p_cross_0             150    150 cross       13.5   3.0
il_crowd_v1_150p_mixed_0             150    150 mixed       12.7   3.0
```
- Warnings printed:
  - `il_crowd_v1_100p_oncoming_0 placed 99 of 100 pedestrians (not enough free space)`
  - `il_crowd_v1_100p_cluster_0 placed 83 of 100 pedestrians (not enough free space)`
  - `il_crowd_v1_150p_oncoming_0 placed 135 of 150 pedestrians (not enough free space)`
  - `il_crowd_v1_150p_cluster_0 placed 126 of 150 pedestrians (not enough free space)`
- Files written:
  - Scenarios: `/root/arena_ws/src/arena/simulation-setup/worlds/gru_learn/scenarios/il_crowd_v1_{050,075,100,150}p_{cross,oncoming,cluster,mixed}_0.json` (16 files, 15–51 KB each)
  - Suite: `/root/arena_ws/src/arena/arena-rosnav/arena_bringup/configs/benchmark/suites/il_crowd_v1.yaml`
  - Previews: `/root/share/crowd_v1_preview/` (host `~/aditya_il_share/crowd_v1_preview/`) and `ops/jazz/crowd_v1_preview/` (open `index.html`)
  - Tool: `/root/arena_ws/src/planners/dynamic_gap/il_tools/il_crowd_scenarios`
- There are 4 routes, one per layout, and each is shared across all ped counts: cross (25.1,10.8)->(13.3,4.2), oncoming (22.1,6.6)->(16.4,20.5), cluster (19.7,20.3)->(19.1,5.7), mixed (11.0,4.3)->(23.7,4.6).
- Launch commands it printed:
  - Plain DynamicGap:
    `docker exec -d il_aditya bash -ic 'roslaunch arena_bringup start_trials.launch tm_modules:=benchmark benchmark_suite:=il_crowd_v1.yaml ped_vmax:=0.25 > /root/il_data/il_crowd_v1_launch.log 2>&1'`
  - MGS: the same command with `man_gap:=true` added, e.g.
    `docker exec -d il_aditya bash -ic 'roslaunch arena_bringup start_trials.launch tm_modules:=benchmark benchmark_suite:=il_crowd_v1.yaml ped_vmax:=0.25 man_gap:=true > /root/il_data/il_crowd_v1_launch.log 2>&1'`
  - Stop: `docker exec il_aditya pkill -INT -f benchmark_resume:=true`
  - Checked that `start_trials.launch` has both args: `man_gap` (default false) and `ped_vmax`. Both runs write the same log name, so for the second run change it (e.g. `il_crowd_v1_mgs_launch.log`) if you want to keep both logs.
- `Pedsim.VMAX`: constants.py line 214 is `VMAX = lp("VMAX", 0.25)`, as expected.

## Problems / needs
- The tool's map lookup does not work for this layout (`worlds/<map>/map/map.yaml`), so `--map-yaml` is needed. Suggested fix in the tool: also accept `os.path.basename(os.path.dirname(dirpath)) == name`.
- The cluster shortfall (83/100, 126/150) comes from the 0.7 m minimum spacing inside the fixed cluster radius (0.8 + 0.15·m m, max 8 groups), not from the map running out of space. If full counts matter, raise the group cap or radius in the tool. The 135/150 for oncoming comes from the Gaussian band around that route. RViz may still leave stale circles when the count drops between stages, which the ordering by placed count is meant to avoid.
- No human action needed. Aditya can launch whenever he wants.
