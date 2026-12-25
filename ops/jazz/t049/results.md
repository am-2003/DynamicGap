# T049 hard_1224_part_jazz: DynamicGap confirmation pass (jazz, 2026-12-24 19:45-20:11 EST)

Setup as T046/T047 (static-map global planner, ff 0, VMAX 0.25, projop off, shadow labels, recorded, T047 watchdog copy: run ended normally). 3 episodes per stage.
Contact = ped centre <= 0.55 m (score_t038.py md5 52e3c0dc, run jazz_hard_1224; stage names were not shortened, no regroup needed).
Min dist = closest ped over the stage's 3 episodes. RTF per episode = Δsim/Δwall from reset to next begin (rtf_t049.py -> results/rtf_per_episode_jazz_hard_1224.csv).

| # | stage | contact eps /3 | contacts | min dist m | GOAL / TIMEOUT | RTF (per ep) |
|---|---|---|---|---|---|---|
| 1 | dean_clusters_6x4_tight_sp0.65_v7_nogroups | 3/3 | 7 | 0.04 | 3 / 0 | 0.77 (0.78, 0.771, 0.769) |
| 2 | col_headon_v6_1 | 2/3 | 2 | 0.47 | 3 / 0 | 0.60 (0.599, 0.602, 0.594) |
| 3 | amended_1224_10_boxedin_bc4v3bc8 | 3/3 | 6 | 0.04 | 1 / 2 | 0.57 (0.563, 0.571, 0.567) |
| 4 | amended_1224_9_pinned_v4bc7 | 0/3 | 0 | 0.58 | 3 / 0 | 0.58 (0.578, 0.578, 0.576) |
| 5 | amended_1224_8_crossstream_v4bc7 | 1/3 | 1 | 0.54 | 3 / 0 | 0.58 (0.581, 0.579, 0.581) |
| 6 | amended_1224_2_midcross_v6_h1 | 0/3 | 0 | 0.59 | 3 / 0 | 0.58 (0.578, 0.58, 0.571) |
| 7 | col_singlecross_v6_2_h1 | 0/3 | 0 | 0.71 | 0 / 3 | 0.59 (0.588, 0.588, 0.585) |
| | **total** | **9/21 = 43%** | **16** | | 16 / 5 | 0.60 (879 s sim / 1463 s wall) |

Clips: clips/ (one per contact episode, 9). Full labelled video: OneDrive hard_1224/jazz/full/.
