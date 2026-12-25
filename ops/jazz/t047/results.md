# T047 amended_v6v11_canon_1224_part_jazz: DynamicGap test pass (jazz, 2026-12-24 18:33-19:12 EST)

Setup as T044/T046 (static-map global planner, ff 0, VMAX 0.25, projop off, shadow labels, recorded, T044/T046 watchdog: run ended normally). 3 episodes per stage. Contact = ped centre <= 0.55 m (score_t038.py, run jazz_merged_canon; CSVs regrouped by scenario file, raw in results/raw/). Min dist = closest ped over the stage's 3 episodes. RTF 0.56.

| # | stage | contact eps /3 | contacts | min dist m | results | mean time s |
|---|---|---|---|---|---|---|
| 1 | amended_1224_1_startcrowd_v6 | 1/3 | 1 | 0.55 | GOAL 3 | 44.2 |
| 2 | amended_1224_2_midcross_v6 | 1/3 | 1 | 0.54 | GOAL 3 | 37.0 |
| 3 | amended_1224_3_latecross_v6 | 0/3 | 0 | 0.56 | GOAL 3 | 26.7 |
| 4 | amended_1224_4_turncross_v6 | 0/3 | 0 | 0.55 | GOAL 3 | 29.3 |
| 5 | amended_1224_5_nwstream_v11 | 2/3 | 2 | 0.49 | GOAL 3 | 29.8 |
| 6 | amended_1224_6_cornerstop_v11 | 0/3 | 0 | 0.59 | GOAL 3 | 37.8 |
| 7 | amended_1224_7_swcross_v11 | 0/3 | 0 | 0.67 | GOAL 3 | 28.0 |
| 8 | amended_1224_8_crossstream_v4bc7 | 2/3 | 5 | 0.38 | GOAL 3 | 49.2 |
| 9 | amended_1224_9_pinned_v4bc7 | 2/3 | 3 | 0.47 | GOAL 3 | 47.8 |
| 10 | amended_1224_10_boxedin_bc4v3bc8 | 2/3 | 3 | 0.29 | GOAL 1 TIMEOUT 2 | 105.8 |

**Overall: 10 of 30 episodes with contact (33%), 15 contacts.**

Clips: clips/ (one per contact episode, 10). Full labelled video: OneDrive merged/jazz/full/.
