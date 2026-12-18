# T018: generate il_crowd_v2 (scattered pedestrians walking to random points), no sims

Approved by Aditya: pedestrians more scattered around the map, always walking towards random points.
Do NOT start, stop or restart any sim (one may be running for T017; leave it alone). Don't delete files.

1. Update the container's `il_tools/il_crowd_scenarios` to snapshot_tool commit c6bed17
   (https://raw.githubusercontent.com/am-2003/DynamicGap/c6bed17/il_tools/il_crowd_scenarios); keep the old copy as
   `/root/il_data/to_be_deleted/il_crowd_scenarios_228eba0`. Read the diff first (adds layout `scatter`, a centre
   preference for routes, and the worlds/<map>/map/map.yaml lookup).
2. Generate (map lookup should now work without --map-yaml; if not, pass it):
   `il_crowd_scenarios --name il_crowd_v2 --map gru_learn --layouts scatter --peds 50,75,100,150 --variants 2 --path-len 14 --timeout 180 --seed 0 --preview /root/share/crowd_v2_preview`
   Checks: suite loads with 8 stages; every JSON parses; every pedestrian has 6 waypoints with waypoint_mode 1.
3. Copy previews + index.html to `~/ops_dynamicgap/ops/jazz/crowd_v2_preview/`.
4. Report the table, warnings, and the launch command (log name il_crowd_v2_dgap_launch.log).
