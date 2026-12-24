# T047 (jazz): merged 25-stage suite; jazz runs the 10 T046 stages of the test pass (after T046)

Aditya authorised this (updated 17:53: 25 stages, test pass split across PCs). No deletions, no code changes; scripts in
`ops/jazz/t047/`. One sim at a time. **Silverbolt runs the other 15 stages in parallel (its T037)**; a third PC may join later.

## The full suite `amended_v6v11_canon_1224.yaml` (25 stages; write it, copy to `ops/jazz/t047/` and upload)
1. T046's 10 stages from `amended_v6v11_1224.yaml` (as finally adjusted by T046), 5→3 episodes.
2. 6 T045 drafts that reproduced a contact: `col_headon_v6_1`, `col_samedir_v11_1`, `col_stopped_v11_1`, `col_crowdcross_v11_2`,
   `col_singlecross_v6_2`, `col_singlecross_bc5_1` (own timeouts).
3. Dean's v7 without groups `dean_clusters_6x4_tight_sp0.65_v7_nogroups.json` (ops/silverbolt/t034, md5 a0b0a712…), timeout 120 s.
4. Summer canonical (silverbolt T035, `gtonedrive:canonical_summer_video/scenarios/`): `canon_summer_2500_trapped`,
   `canon_summer_2658_dense`, `canon_summer_3533_dead_end`, timeout 30 s.
5. best_case_MGS_scenarios_1221_v5 stages that had contacts, with their v5 timeouts: `il_crowd_v5a_035p_mixed_edge_1`,
   `il_crowd_v5b_035p_route_scatter_0`, `il_crowd_v5b_035p_route_scatter_1`, `il_crowd_v1_050p_mixed_0_lite_fg3`,
   `il_eval_v11_50ped_bottom_left_fg3` (scenario `0_50ped_middle_start_v11_fg3.json`).
Peds ascending within each group (RViz stale circles); header comment listing each stage's source. Write also the two part files
`..._part_jazz.yaml` (group 1 = T046's 10 stages) and `..._part_silverbolt.yaml` (groups 2–5, 15 stages; silverbolt builds an
identical one itself; compare md5 of the scenario files with silverbolt's T037 report if it exists). Upload suite, part files and all
scenario files with an md5 list to `gtonedrive:amended_v6v11_1224/merged/`.

## jazz's share of the test pass
Run `..._part_jazz.yaml`: DynamicGap, 3 episodes per stage (30 episodes), setup exactly as T044/T046 (static-map global planner,
ff 0, VMAX 0.25, projop off, shadow labels, recorded, mbf watchdog). Score with `score_t038.py` (run `jazz_merged_canon`).
Contact clips (T043 overlay) to `ops/jazz/t047/clips/`; upload results, clips and the full video to `gtonedrive:amended_v6v11_1224/merged/jazz/`.
Report (short): per-stage contact eps /3, contacts, min distance, goals/timeouts, and the md5 list. If silverbolt's T037 report is
already in `ops/silverbolt/done/`, also give the combined 25-stage contact-episode rate vs the baselines on this setup
(best_case v5 6/50 = 12%, Ewan's 50ped_daniel 5/50 = 10% with and without dyn agents in the global planner).
