# T007: why do some snapshot pedestrians not move? (diagnose; do not change the suites yet)

Aditya drove il_drive_snapshots_v1 (il_snapshots_v1 = his 40 manual snapshots, then il_dgap_fail_v1).
Two problems: (a) "some pedestrians were generated with the circles but not moving", (b) goals too close
(that one is handled separately). Find the cause of (a). He stopped the run via Claude Code on jazz; check
nothing is running first (rule 2).

1. Static check of every scenario file `simulation-setup/worlds/gru_learn/scenarios/il_snapshots_v1_*.json`
   and `il_dgap_fail_v1_*.json`, per pedestrian: spawn `pos`, `waypoints`, `waypoint_mode`, the path length
   along its waypoints, distance from spawn to the first waypoint after it, whether any waypoint lies
   inside a static obstacle or outside the map's free space (use the map image/yaml of gru_learn), and the
   snapshot .meta.json speed of that pedestrian (/root/share/snapshots/*.meta.json `ped_speeds`,
   and `next_waypoint_from_source`). Compare with the template scenario each came from
   (`source_scenario` in the meta). List pedestrians that look suspicious and why.
2. Find out from the task generator / pedsim code what `waypoint_mode` 1 means (loop? stop at the end?
   random?) and what happens when an agent's first waypoint equals its spawn point, or two consecutive
   waypoints are equal, or a waypoint is unreachable.
3. Short live check: run the first 10 stages of il_snapshots_v1 with plain DynamicGap, detached, recorded
   (`record_il:=true il_data_root:=/root/il_data/dgap_auto_test`, a temporary suite file
   `il_snapshots_v1_first10.yaml` with stages 00-09), and from the bag list, per stage, the pedestrians
   whose speed stays below 0.05 m/s for more than 5 s of the 15 s. Match them to the scenario entries
   (pedsim id == scenario name, e.g. agent17) and to the suspicious list from step 1.
4. Report: how many still pedestrians per stage, the cause(s) with evidence, and the exact fix you
   recommend in `il_snapshot_lib.py` (agent_entry / next_waypoint_index / build_scenario) or the suite.
   Do not edit code or regenerate suites.
