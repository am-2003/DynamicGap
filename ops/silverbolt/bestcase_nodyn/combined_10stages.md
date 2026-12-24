# best_case_MGS_scenarios_1221_v5, DynamicGap, global planner static map only (no dyn agents), recorded with softmax labels: combined 10 stages

Stages 1-6: jazz T044 (`ops/jazz/bestcase_nodyn/episodes_jazz_bestcase_nodyn.csv`). Stages 7-10: silverbolt T032 (`episodes_silverbolt_bestcase_nodyn.csv`).
Same setup on both PCs (ff 0, VMAX 0.25, projop false, costmap 1a4b11d6, shadow_labels_local build with identical source md5s, model ba43bd2e). Contact = robot-ped centre <= 0.55 m (score_t038.py).

| # | stage | machine | episodes | goals | contact eps | contacts | mean time s (all / goal) |
|---|---|---|---|---|---|---|---|
| 1 | il_crowd_v5a_035p_mixed_edge_2 | jazz | 5 | 5 | 0 | 0 | 41.3 / 41.3 |
| 2 | il_crowd_v5a_035p_mixed_edge_0 | jazz | 5 | 5 | 0 | 0 | 40.4 / 40.4 |
| 3 | il_crowd_v5a_035p_mixed_edge_1 | jazz | 5 | 5 | 1 | 1 | 33.8 / 33.8 |
| 4 | il_crowd_v5b_035p_route_scatter_0 | jazz | 5 | 4 (TIMEOUT) | 1 | 1 | 80.8 / 70.9 |
| 5 | il_crowd_v5b_035p_route_scatter_1 | jazz | 5 | 5 | 1 | 1 | 54.1 / 54.1 |
| 6 | il_snapshots_v2_09_lite_fg3 | jazz | 5 | 5 | 0 | 0 | 28.4 / 28.4 |
| 7 | il_crowd_v1_050p_mixed_0_lite_fg3 | silverbolt | 5 | 5 | 2 | 2 | 72.9 / 72.9 |
| 8 | il_eval_v11_50ped_bottom_left_fg3 | silverbolt | 5 | 5 | 1 | 3 | 34.4 / 34.4 |
| 9 | il_eval_sg11_50ped_fg3 | silverbolt | 5 | 5 | 0 | 0 | 28.1 / 28.1 |
| 10 | il_eval_v3_50ped_bottom_left_fg3 | silverbolt | 5 | 5 | 0 | 0 | 26.9 / 26.9 |
| | **total** | | **50** | **49** | **6** | **8** | |

Superseded, not in the total: jazz T044's partial stage 7 (3 complete episodes + 1 CUT_OFF by the mbf segfault):

| # | stage | machine | episodes | goals | contact eps | contacts | mean time s (all / goal) |
|---|---|---|---|---|---|---|---|
| 7 | il_crowd_v1_050p_mixed_0_lite_fg3 | jazz (superseded) | 3 | 3 | 0 | 0 | 55.8 / 55.8 |
