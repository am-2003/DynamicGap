# Ewan 50ped_daniel v2..v11: DynamicGap with no dynamic agents in the global planner (silverbolt)

silverbolt T027 (v2..v6, 2026-12-24) + T025 (v7..v11, 2026-12-24), run `silverbolt_ff0_nodyn`. Setup: pedsim force factor 0, ped VMAX 0.25,
projection_operator false, rto global costmap = static map only (`global_costmap_params.yaml` md5 1a4b11d6…: ac375646's two lines +
41b5849's `obstacle_layer: {enabled: false}` / `semantic_layer: {observation_sources: ""}`), DynamicGap drives (`learned_gap_scorer` false),
shadow scorer + score labels only for display, RViz screen-recorded. Contact = robot-ped centre ≤ 0.55 m (score_t038.py). 5 episodes per env, 180 s timeout.

Before = same suite with the dynamic global costmap: jazz T035 `jazz_ff0`, sunstreaker T035 `sun_ff0` (from `ops/jazz/ewan_analysis/episodes.csv`), jazz T040 recorded rerun (v6, v11 only, 10 eps).

| env | **no-dyn global planner (silverbolt)** contact eps | which eps | GOAL | jazz_ff0 T035 | sun_ff0 T035 | jazz T040 rec | mean time s (no-dyn / jazz_ff0) | closest ped m (no-dyn / jazz_ff0) | source |
|---|---|---|---|---|---|---|---|---|---|
| v2 | **0/5** | – | 5/5 | 0/5 | 0/5 | – | 28.7 / 31.8 | 0.793 / 0.675 | T027 |
| v3 | **1/5** | 3 | 5/5 | 0/5 | 2/5 | – | 27.3 / 27.4 | 0.468 / 0.567 | T027 |
| v4 | **1/5** | 3 | 5/5 | 0/5 | 0/5 | – | 47.8 / 40.5 | 0.495 / 0.719 | T027 |
| v5 | **0/5** | – | 5/5 | 0/5 | 0/5 | – | 29.4 / 29.8 | 0.782 / 0.812 | T027 |
| v6 | **1/5** | 0 | 5/5 | 5/5 | 4/5 | 6/10 | 37.4 / 39.9 | 0.489 / 0.497 | T027 |
| v7 | **0/5** | – | 5/5 | 0/5 | 2/5 | – | 37.1 / 42.6 | 0.650 / 0.614 | T025 |
| v8 | **0/5** | – | 5/5 | 0/5 | 0/5 | – | 27.6 / 30.6 | 0.553 / 0.618 | T025 |
| v9 | **0/5** | – | 5/5 | 0/5 | 1/5 | – | 34.8 / 39.3 | 0.588 / 0.552 | T025 |
| v10 | **0/5** | – | 5/5 | 0/5 | 0/5 | – | 20.9 / 19.4 | 0.641 / 0.753 | T025 |
| v11 | **2/5** | 0,2 | 5/5 | 0/5 | 4/5 | 4/10 | 23.7 / 19.5 | 0.460 / 0.558 | T025 |
| **total** | **5/50** | | 50/50 | 5/50 | 13/50 | v6 6/10, v11 4/10 | | | |

## Read
- No-dyn global planner, all 10 envs: **5/50 contact episodes, 50/50 GOAL** (v3 1, v4 1, v6 1, v11 2). jazz_ff0 with the dynamic global costmap: 5/50 (all on v6, 5/5); sun_ff0: 13/50.
- Same total as jazz_ff0, but it is distributed differently: v6 drops from 5/5 (and T040 6/10) to 1/5. v3, v4 and v11 each pick up graze contacts. On v3 and v11, sun_ff0 had contacts with the dynamic costmap too (v3 2/5, v11 4/5).
- All contacts are grazes: min distance 0.46–0.50 m and ≤ 1.4 s long, and every episode still reaches the goal.
- With 5 episodes per env, a 0/5 vs 1/5 difference is within the run-to-run spread already seen between jazz, sunstreaker and the T040 rerun on the same suite. It is not evidence of a change.

## Clips (12 s, first contact −6..+6 s), `ops/silverbolt/ewan_nodyn/clips/` and OneDrive `ewan_replicate_1222/nodyn_global_planner/silverbolt/clips/`
| clip | first contact t s | min m | contact s | ped |
|---|---|---|---|---|
| t027_silverbolt_dgap_ff0_nodyn_v3_ep03_contact_t29.3.mp4 | 29.3 | 0.468 | 0.41 | agent12 |
| t027_silverbolt_dgap_ff0_nodyn_v4_ep03_contact_t31.0.mp4 | 31.0 | 0.495 | 1.03 | agent14 |
| t027_silverbolt_dgap_ff0_nodyn_v6_ep00_contact_t19.9.mp4 | 19.9 | 0.489 | 0.44 | agent25 |
| t025_silverbolt_dgap_ff0_nodyn_v11_ep00_contact_t23.6.mp4 | 23.6 | 0.460 | 1.38 | agent26 |
| t025_silverbolt_dgap_ff0_nodyn_v11_ep02_contact_t5.8.mp4 | 5.8 | 0.496 | 1.16 | agent42 |

Full labelled videos (OneDrive only): `t027_silverbolt_dgap_ff0_nodyn_v2v6_full_labelled.mp4` (v2..v6, 25 min) and `t025_silverbolt_dgap_ff0_nodyn_v7v11_full_labelled.mp4` (v7..v11).
Per-episode CSVs: `episodes_silverbolt_ff0_nodyn_v2v6.csv` (T027) and `episodes_silverbolt_ff0_nodyn.csv` (T025).
