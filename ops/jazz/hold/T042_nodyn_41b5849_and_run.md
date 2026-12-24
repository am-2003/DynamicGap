# T042: apply Abdel's follow-up 41b5849 (dynamic agents really removed from the global planner), then do T041's run

Aditya asked to queue this. Abdel's first commit (ac375646, the two lines) was wrong by his own follow-up, 41b5849
(ivaROS/arena-simulation-setup, 2026-05-02: "last commit was wrong ... Now dynamic agents have been removed"). Silverbolt
T025 applied it and verified 0 peds in the global costmap. Do the same here. LOCAL only, never pushed.

1. In `simulation-setup/entities/robots/rto/configs/costmaps/global_costmap_params.yaml` (backed up as `.bak_nodyn`) use
   exactly silverbolt's attempt-2 file: the two lines plus 41b5849's `obstacle_layer: {enabled: false}` and
   `semantic_layer: {observation_sources: ""}` (see `ops/silverbolt/done/T025_no_dyn_agents_global_planner_with_score_labels.md`
   and the costmap file copy it uploaded; check against the actual 41b5849 diff if you can fetch ivaROS/arena-simulation-setup).
   Report md5 (silverbolt's: 1a4b11d6…). Update `ops/jazz/t041/REVERT.md`.
2. Launch exactly as T041 step 4 (shadow params, labels keeper, recording, mbf watchdog). In the first 3 min:
   `ops/jazz/t041/costmap_ped_check.py` must show 0 peds on lethal global-costmap cells (walls still lethal), local costmap
   unchanged; plus all T041 checks; recording still -> `ops/jazz/t042/recording_check.jpg`. Any failure: stop and report.
3. Complete T041 steps 4-6 for v2..v6 (5 eps each), recording mandatory as in T041. Run name `jazz_ff0_nodyn`. Compare per
   env with T035 `jazz_ff0` (v2..v6 5/25, all v6) and T040 (v6 6/10). Clips to `ops/jazz/ewan_nodyn/clips/`, upload to
   `gtonedrive:ewan_replicate_1222/nodyn_global_planner/jazz/`. Then also write a combined 10-env table with silverbolt
   T025 (`ops/jazz/ewan_nodyn/combined_v2v11.md`).
