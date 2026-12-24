# T034 (silverbolt): run Abdel's cluster scenario (Dean's "v7"), DynamicGap, 10 episodes, same setup as T032

Aditya authorised this run. Scenario file: `ops/silverbolt/t034/dean_clusters_6x4_tight_sp0.65_v7.json` (from Abdel; 41 peds:
6 west-walking clusters of 4 + 1 solo at the default ped speed, and an eastbound "wall" of 4 clusters of 4 with per-agent
`"vmax": 0.8`; `pedestrian_groups` with `spawn_in_formation`, `lateral_spacing` 0.65; start (8,12), goal (19.5,12)). Map gru_learn.

1. Nothing running (rule 2). Install the json into the scenarios folder the Ewan suites use, without overwriting; report md5.
2. **Before running, check the task_generator / pedsim on silverbolt actually honours** (a) per-agent `vmax` (the wall must move at
   0.8 while the others use VMAX 0.25), (b) `pedestrian_groups` / `group` / `spawn_in_formation`, (c) `waypoint_mode` 0. Read the code
   paths; then confirm in the first episode from `/pedsim_simulator/pedsim_agents_data` (wall agents' speed ~0.8, others ≤ 0.25,
   cluster members start in formation). If (a) or (b) is not supported, **stop and report needs-human** with what's missing; do
   not change code.
3. Suite `abdel_v7_cluster_rec.yaml`: this one stage, map gru_learn, 10 episodes, timeout 120 s (refuse to overwrite).
   Setup exactly as T032 (static-map global planner md5 1a4b11d6…, force factor 0, VMAX 0.25, projop false, `shadow_labels_local`
   build, model md5 ba43bd2e…, `start_trials_t041_shadow.launch`, labels_keeper, mbf watchdog, record_view `second`). First-3-min checks
   as T032 + recording still -> `ops/silverbolt/t034/recording_check.jpg`. Data root `/root/il_data/abdel_v7_cluster_rec`.
4. After: score with `score_t038.py` (run `silverbolt_abdel_v7`), 12 s contact clips with the same overlay (env name in the banner),
   full labelled video. CSVs + clips to `ops/silverbolt/abdel_v7/`. Upload all to `gtonedrive:abdel_v7_cluster/silverbolt/`.
5. Report short: per-episode result, time, contacts (min distance, robot speed), and which way the robot went past the clusters
   (north gap above y=12 vs bottom gap, as in Dean's figure: crossing side at the C2 cluster's x).
