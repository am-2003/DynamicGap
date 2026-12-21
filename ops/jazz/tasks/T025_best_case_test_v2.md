# T025: new test suite best_case_test_1221_v2 for Aditya (files only, no sims)

Aditya (after his refine pass on best_case_MGS_candidates_1221): "the last two environments I really liked"
(il_crowd_v1_050p_mixed_0 and il_crowd_v2_075p_scatter_1). Wants: mixed with some peds milling more around the edges;
the randomized one with fewer peds (it was laggy), peds and their trajectories closer to the goal path and the goal.
"Also take a look at the current ones, create a new suite for me to test." Do NOT start or stop any sim. Don't delete files.

1. Update the container's il_crowd_scenarios to snapshot_tool commit c3d0306
   (https://raw.githubusercontent.com/am-2003/DynamicGap/c3d0306/il_tools/il_crowd_scenarios); keep the old copy in /root/il_data/to_be_deleted/.
   New layouts: mixed_edge (cross/oncoming/cluster + 30% groups milling 2-3.5 m off the route) and route_scatter
   (random walkers kept within --corridor m of the route, ~1/3 of waypoints within 3 m of the goal).
2. Generate (name il_crowd_v3, map gru_learn, seed 1, timeout 90, path-len 13, preview to /root/share/crowd_v3_preview):
   - `--layouts mixed_edge --peds 50 --variants 3`
   - `--layouts route_scatter --peds 40,50 --variants 2 --corridor 4`
   Run the two as separate calls with names il_crowd_v3a and il_crowd_v3b (the tool refuses to overwrite).
   Check: all peds placed, robot ≥ 2.5 m from every ped at spawn.
3. Read Aditya's keep list from the refine pass: /root/share/snapshots/best_case_MGS_1221_keep.txt (and any other keep file
   written today under /root/share/snapshots/). List what he kept.
4. Build suite `best_case_test_1221_v2.yaml`: Aditya's kept stages (if any) + il_crowd_v1_050p_mixed_0 (original, timeout 90)
   + the 7 new v3 stages. 1 episode each, ped count ascending (40 before 50). Header comment saying what's in it and why.
5. Copy suite, the new scenario JSONs and the previews (+ index.html) to ~/ops_dynamicgap/ops/jazz/best_case_v2/.
6. Sim speed note: from T016/T022 data, give the expected real-time factor at 40 and 50 peds.
7. Report: kept list, the suite's stages (name, layout, peds, route length), and the commands (il_keep --loop with
   --keep-file /root/share/snapshots/best_case_test_1221_v2_keep.txt, launch with man_gap:=true detached, stop).
