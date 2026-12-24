# T037 (silverbolt): the 15 non-T046 stages of the merged suite, one DynamicGap test pass (3 episodes each)

Aditya authorised this (17:53). The merged 25-stage suite is being split across PCs: jazz runs T046's 10 new stages (its T047),
silverbolt runs these 15, which don't depend on T046. No deletions, no code changes; scripts in `ops/silverbolt/t037/`. One sim
at a time. Install new files without overwriting; report the md5 of every scenario file installed.

## Stages (`amended_v6v11_canon_1224_part_silverbolt.yaml`, 3 episodes each, peds ascending within each group)
1. 6 T045 drafts that reproduced a contact, from `ops/jazz/t045/scenarios/`: `col_headon_v6_1`, `col_samedir_v11_1`,
   `col_stopped_v11_1`, `col_crowdcross_v11_2`, `col_singlecross_v6_2`, `col_singlecross_bc5_1` (timeouts as in
   `ops/jazz/t045/t045_collision_drafts.yaml`).
2. `dean_clusters_6x4_tight_sp0.65_v7_nogroups.json` (already installed, T036), timeout 120 s.
3. Your T035 `canon_summer_2500_trapped`, `canon_summer_2658_dense`, `canon_summer_3533_dead_end`, timeout 30 s.
4. best_case v5 stages with contacts, v5 timeouts (suite + scenarios at `gtonedrive:best_case_MGS_scenarios_1221_v5/`; you
   already have stage 7/8 files from T032): `il_crowd_v5a_035p_mixed_edge_1`, `il_crowd_v5b_035p_route_scatter_0`,
   `il_crowd_v5b_035p_route_scatter_1`, `il_crowd_v1_050p_mixed_0_lite_fg3`, `il_eval_v11_50ped_bottom_left_fg3`.

## Run
DynamicGap, setup exactly as T032/T035/T036 (static-map global planner md5 1a4b11d6…, ff 0, VMAX 0.25, projop off, shadow labels,
recorded with record_view `second`, watchdog). Score with `score_t038.py` (run `silverbolt_merged_canon`). Note the RTF.
Contact clips (same overlay, stage name in banner) to `ops/silverbolt/t037/clips/`; upload suite, md5 list, results, clips and
full video to `gtonedrive:amended_v6v11_1224/merged/silverbolt/`.
Report (short): per-stage contact eps /3, contacts, min distance, goals/timeouts, overall contact-episode rate for these 15 stages,
and the md5 list.
