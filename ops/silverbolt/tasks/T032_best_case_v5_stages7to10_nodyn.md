# T032 (silverbolt): finish jazz T044 — best_case_v5 stages 7-10, DynamicGap, no dyn agents in global planner, recorded with softmax labels

Aditya authorised this run (12:40). Jazz T044 ran stages 1-6 (+3 of 5 episodes of stage 7) of
`best_case_MGS_scenarios_1221_v5.yaml`, then move_base_flex segfaulted (see `ops/jazz/done/T044_restart_best_case_v5_run.md`).
Silverbolt runs the rest: **stage 7 (all 5 episodes, replacing jazz's partial stage 7), 8, 9, 10**, 5 episodes each, timeouts
as in the suite file. Settings must be identical to jazz T044 — use its setup list verbatim (`ops/silverbolt/hold/T026_*.md`
"Setup that must hold": ff 0 md5 248032250af5…, VMAX 0.25, projop false, costmap md5 1a4b11d6…, `shadow_labels_local`
build, model md5 ba43bd2e…, `start_trials_t041_shadow.launch`, labels_keeper, recording via record_view). This is the same
setup as your T025/T027, which should still be in place: confirm, don't rebuild unless something differs.

1. Check nothing is running (rule 2). New suite file `best_case_v5_s7to10_nodyn_rec.yaml` = stages 7-10 of the suite, file
   order (refuse to overwrite). If the suite or these 4 scenario jsons are missing, download from
   `gtonedrive:best_case_MGS_scenarios_1221_v5/` (suite + `scenarios/`), install without overwriting; report md5s and compare
   with the list in jazz T043/T044 reports if given.
2. Launch with jazz T044's watchdog (`ops/jazz/t044/t044_watchdog.sh`: stop if mbf_costmap_nav missing 60 s), data root
   `/root/il_data/bestcase_nodyn_rec_s7to10`. First 3 min: params, `ops/jazz/t041/costmap_ped_check.py` (0 peds lethal in global
   costmap), `/rto/manual_gap_sample` ~10 Hz, labels ~10 Hz, recording still -> `ops/silverbolt/t032/recording_check.jpg`
   (labels + purple global plan visible). Any failure: stop and report.
3. After the run: score with `ops/jazz/ewan_analysis/score_t038.py` (run name `silverbolt_bestcase_nodyn`), 12 s clips centred on
   each contact (`make_clips_t043.py`, same overlay + "global planner: static map only"), full labelled video. Clips to
   `ops/silverbolt/bestcase_nodyn/clips/`, csvs to `ops/silverbolt/bestcase_nodyn/`.
4. Combined 10-stage table `ops/silverbolt/bestcase_nodyn/combined_10stages.md`: stages 1-6 from jazz T044
   (`ops/jazz/bestcase_nodyn/*.csv`), stages 7-10 from this run; per stage episodes, goals, contact episodes, contacts,
   mean time; machine column. Note that stage 7 on jazz (3 eps) is superseded.
5. Upload to `gtonedrive:best_case_MGS_scenarios_1221_v5/dg_nodyn_labels/silverbolt/` (rclone copy, check). Also upload jazz's
   held T044 outputs only if they are reachable from here (they are not; just say so).
Keep the report short.
