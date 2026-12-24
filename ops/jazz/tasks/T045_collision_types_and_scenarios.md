# T045 (jazz): collision types in v6/v11 and the other envs, and draft scenarios that reproduce them

Aditya authorised this (PDF next steps 1–2). He is building an amended 10-env suite himself; this feeds it. No deletions;
no code changes in dynamic_gap/arena repos (scripts go in `ops/jazz/t045/`). Check nothing is running first (rule 2).

## Part 1: categorise every contact (analysis only)
Contacts list: `ops/silverbolt/t029/contacts_all.csv` (43 contacts: jazz_ff0 5, sun_ff0 18, sun_ff03 15, silverbolt no-dyn 5)
plus jazz T040 (v6/v11 ×10, recorded) and best_case T044 (`ops/jazz/bestcase_nodyn/contacts_jazz_bestcase_nodyn.csv`) and
silverbolt T032 (`ops/silverbolt/bestcase_nodyn/contacts_silverbolt_bestcase_nodyn.csv`). Use the session bags you have
(jazz T035/T040/T044 under `/root/share/` and `/root/il_data/`, sunstreaker sessions used by T039b). For silverbolt no-dyn/T032
contacts you have no bags: use `ops/silverbolt/t033/paths_for_figure.npz` + the clips, and mark those rows "no bag".
For each contact (bag available) compute at contact start and over the 3 s before:
- env/stage, run, episode, t, robot xy, distance from start, robot speed and heading;
- the contacting ped's speed and heading, and approach type from the relative geometry: **head-on**, **crossing** (from left/right),
  **overtaking/from behind**, **robot into slow/standing ped**, **ped into stopped robot**;
- peds within 1.5 m and 3 m, boxed-in (T039b definition), gap switches in the 3 s before (from the planner logs or switch counter
  if recorded; else say n/a), whether the global plan passed within 0.5 m of that ped 2 s before.
Group into collision types (expect 4–6). Write `ops/jazz/t045/collision_types.md`: a table of types with count per env and run,
2–3 lines each describing the situation, and the clip names that show it. Also `contacts_categorised.csv`. Focus the write-up on
v6 and v11 first (step 1), then the other envs (v3, v4, v7, v9, best_case stages 3–5, 7, 8) (step 2).

## Part 2: draft scenarios that reproduce each type
- For each type pick 2–3 representative contacts with bags and make snapshot scenarios with the snapshot tool
  (`il_snapshot --bag SESSION --episode N --at <contact t − 5 s>`; robot start = robot pose then, goal = robot position ~8–10 m further
  along its actual path or the episode goal if closer; peds with their remaining waypoints). gru_learn format, same as Abdel's
  `ops/silverbolt/t034/dean_clusters_6x4_tight_sp0.65_v7.json`. Name `col_<type>_<env>_<n>.json`, ~12–15 s timeout.
- **Check they reproduce:** suite `t045_collision_drafts.yaml`, each scenario 3 episodes, DynamicGap, jazz's current setup
  (same as T044: static-map global planner, ff 0, VMAX 0.25, projop off, shadow labels, recorded with record_view, T044 watchdog
  for the mbf crash). Score with `score_t038.py`; per scenario: contact episodes /3, min distance, result.
- Keep the scenarios where ≥ 1 of 3 episodes has a contact (or min ped distance < 0.65 m) as "reproduces"; list the rest as
  "doesn't reproduce" with a guess why. Clips of the reproduced contacts (12 s, same overlay as T043, env name in banner).
- Outputs: `ops/jazz/t045/scenarios/` (all jsons), `t045/results.md` (table per scenario: type, source contact, reproduces?,
  contacts/3, min distance, clip), clips to `ops/jazz/t045/clips/`. Upload everything to `gtonedrive:collision_scenarios_t045/`.
  Also upload jazz's held T044 outputs to `gtonedrive:best_case_MGS_scenarios_1221_v5/dg_nodyn_labels/jazz/` (Aditya's next step 6).
Report short. If the snapshot tool isn't installed in this container, say so and hand-write the jsons from the bag state instead.
