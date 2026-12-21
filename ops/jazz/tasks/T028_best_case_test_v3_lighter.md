# T028: lighter suite best_case_test_1221_v3 (less crowded, clearer goal area), then relaunch non-compliant for Aditya

Aditya: "reduce density around the goal, can reduce density overall, it's too crowded now. Need a good balance."
"also make sure v11 and sg11 are there regardless. Could include v3 too." He drives MGS with k/n; non-compliant peds (T027).
Rules: one sim at a time; don't delete files (move to /root/il_data/to_be_deleted); VMAX stays 0.25; nothing else changed.

1. Update il_crowd_scenarios to snapshot_tool commit b86ff74 (adds --goal-share, --goal-free); old copy to to_be_deleted.
2. Generate (gru_learn, seed 2, timeout 90, path-len 13, preview /root/share/crowd_v4_preview):
   - il_crowd_v4a: `--layouts mixed_edge --peds 35 --variants 3 --goal-free 3`
   - il_crowd_v4b: `--layouts route_scatter --peds 30,35 --variants 2 --corridor 5 --goal-share 0.1 --goal-free 3`
3. Lighter copies of the snapshot stages in best_case_test_1221_v2 (dgap_fail_v2_05/06/07, snapshots_v2_06/09/21 and the 3 il_crowd_v1/v2 ones):
   new JSON `<name>_lite.json` next to the original (original untouched): drop every ped whose spawn is within 3 m of the goal,
   then drop random peds (seed 0) until 35 remain (crowd_v2_075p_scatter_1: until 40). Keep everything else identical.
   Check robot ≥ 1 m from every remaining ped at spawn.
4. Suite `best_case_test_1221_v3.yaml`, 1 episode each, peds ascending (RViz stale circles):
   v4b 30p ×2, v4a 35p ×3, v4b 35p ×2, the _lite stages (40 s snapshots, 90 s others), then **unchanged** il_eval_v11_50ped_bottom_left,
   il_eval_sg11_50ped, il_eval_v3_50ped_bottom_left (90 s, copied from il_eval_heldout_v2). Header comment: what and why.
5. Copy suite + new JSONs + previews to ~/ops_dynamicgap/ops/jazz/best_case_v3/.
6. Relaunch for Aditya: stop the running sim cleanly (`pkill -INT -f benchmark_resume:=true`, `pkill -f roslaunch`, `pkill -f il_tools/il_keep`,
   check nothing left), move an existing keep file `/root/share/snapshots/best_case_test_1221_v3_keep.txt` aside if any, then:
   `DISPLAY=:1 xhost +local:root`
   `docker exec -d il_aditya bash -ic 'rosrun dynamic_gap il_keep --loop --keep-file /root/share/snapshots/best_case_test_1221_v3_keep.txt'`
   `docker exec -d -e PEDSIM_NONCOMPLIANT=1 il_aditya bash -ic 'roslaunch arena_bringup start_trials.launch man_gap:=true tm_modules:=benchmark benchmark_suite:=best_case_test_1221_v3.yaml ped_vmax:=0.25 > /root/il_data/best_case_test_1221_v3_launch.log 2>&1'`
   Confirm pedsim_simulator has PEDSIM_NONCOMPLIANT=1 after the benchmark_resume relaunch. Leave it running.
   Before stopping, save the old keep file /root/share/snapshots/best_case_test_1221_v2_noncomp_keep.txt contents in the report.
7. Report: stage table (name, layout, peds, route m, timeout), what he kept in the v2 noncomp pass, launch confirmed, stop command.
