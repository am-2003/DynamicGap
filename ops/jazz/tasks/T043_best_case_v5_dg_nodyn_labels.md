# T043 (jazz): DynamicGap on best_case_MGS_scenarios_1221_v5 all 10 stages, no dynamic agents in the global planner, recorded with softmax labels

Aditya: also run DynamicGap on his own 10-stage suite `best_case_MGS_scenarios_1221_v5.yaml`, with **exactly the same
setup as the Ewan no-dyn runs** (jazz T041/T042, silverbolt T025), split between jazz and silverbolt. Settings must be
identical on both machines. Aditya authorised this task. LOCAL changes only, never pushed. Recording mandatory as in T041.

Setup that must hold (report each value; stop and report any mismatch you can't fix by copying the other PC's state):
- pedsim force factor 0 really 0 (ped_agent.cpp md5 248032250af5…), VMAX 0.25, projection_operator false;
- global costmap with Abdel's 41b5849 (the file silverbolt T025 used, md5 1a4b11d6…; 0 peds lethal in the global costmap,
  check with `ops/jazz/t041/costmap_ped_check.py` in the first 3 min);
- dynamic_gap on the local `shadow_labels_local` branch: `ops/jazz/t041/shadow_labels_local.patch` + Anthony's
  `score_labels/dynamic_gap.patch` + global plan display enabled in arena.rviz; built. Report `git log --oneline -3`, and md5 of
  `src/Planner.cpp`, `src/visualization/TrajectoryVisualizer.cpp`, `il_tools/il_score_labels`, `rviz/arena.rviz`;
- shadow scorer = base BC `aditya_ewan_r0_retrain_seed2/gap_scorer.json` md5 ba43bd2e3d98e664c9f4b9e8f1e7afab;
- launch, helpers and checks exactly as jazz T041 step 4 (`start_trials_t041_shadow.launch`, `labels_keeper.sh`, watchdog).
Also run `ops/parity_check.sh` and save it as `ops/jazz/t043/parity.txt`.

Suite: the 10 stages of `best_case_MGS_scenarios_1221_v5.yaml` in file order, 5 episodes each, timeouts as in the file.
This PC runs ALL 10 stages (Aditya swapped: jazz = his suite, silverbolt = Ewan v2..v6) (new suite file `best_case_v5_all_nodyn_rec.yaml`, refuse to overwrite). If the suite or any of its scenario jsons is missing here,
download them from `gtonedrive:best_case_MGS_scenarios_1221_v5/` (suite + `scenarios/`; `rclone --config ~/aditya_rclone.conf copy`,
snap rclone on silverbolt), install without overwriting, and report md5s of the 10 scenario jsons (the two PCs' lists
must match; jazz's container has the originals).

After the run: score with `ops/jazz/ewan_analysis/score_t038.py` (run name `jazz_bestcase_nodyn`), 12 s clips centred on each contact with
the T041 overlay + "global planner: static map only", full labelled video, clips to `ops/jazz/bestcase_nodyn/clips/`, upload everything to
`gtonedrive:best_case_MGS_scenarios_1221_v5/dg_nodyn_labels/jazz/`. Report a per-stage table (episodes, goals, contact
episodes, contacts, mean time) and the clip list. Changes stay in place (REVERT docs exist from T041/T025).

**Start now.** T042 (Ewan v2..v6) was moved to hold and is going to silverbolt (its T027); Aditya stopped jazz's partial
T042 run by hand. First: check nothing is left running (sim, record_view, labels_keeper, watchdog); move any partial
`/root/il_data/ewan_nodyn_rec*` T042 data to `/root/il_data/_discarded/t042_stopped_swap/` (move, not delete). Jazz has only
the two ac375646 lines in the costmap file so far: apply 41b5849 exactly as described in `ops/jazz/hold/T042_nodyn_41b5849_and_run.md`
step 1 (silverbolt T025's file, md5 1a4b11d6…) before running. After the run, diff your settings report against silverbolt
T027's (`ops/silverbolt/t027/parity.txt`) and list every difference that is not host/date.

**Restart note (Aditya, 11:31):** Aditya stopped the first T043 attempt by hand (it looked stalled after he clicked the
desk RViz window) and wants it restarted. If `/root/il_data/bestcase_nodyn_rec` exists from that attempt, move it to
`/root/il_data/_discarded/t043_attempt1_stopped/` (move, not delete), check nothing is left running (sim, record_view,
ffmpeg, il_score_labels, labels_keeper, watchdog, stale rviz on :95), and start again from stage 1. Everything else as above.
