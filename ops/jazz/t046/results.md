# T046 amended_v6v11_1224: DynamicGap test run (jazz, 2026-12-24 16:51-18:00 EST)

Setup as T044 (static-map global planner, ff 0, VMAX 0.25, projop off, shadow labels, recorded, T044 watchdog: no mbf crash). Contact = ped centre <= 0.55 m (score_t038.py). Min dist = closest ped over the stage's 5 episodes.

| # | stage | source / type | peds | route m | contact eps | min dist m | goals | mean time s |
|---|---|---|---|---|---|---|---|---|
| 1 | amended_1224_1_startcrowd_v6 | v6-like, contacts near the start | 50 | 16.0 | 2/5 | 0.49 | GOAL 5 | 47.4 |
| 2 | amended_1224_2_midcross_v6 | v6-like, middle crossing | 50 | 15.1 | 2/5 | 0.54 | GOAL 5 | 31.8 |
| 3 | amended_1224_3_latecross_v6 | v6-like, late single crossings near the old goal | 50 | 15.9 | 1/5 | 0.51 | GOAL 5 | 29.0 |
| 4 | amended_1224_4_turncross_v6 | v6-like, contacts where the source robot turned south at 7-8 m | 50 | 15.6 | 0/5 | 0.61 | GOAL 5 | 28.1 |
| 5 | amended_1224_5_nwstream_v11 | v11-like, the north-west crossing stream | 50 | 12.2 | 2/5 | 0.14 | GOAL 5 | 41.0 |
| 6 | amended_1224_6_cornerstop_v11 | v11-like, robot braking at the corner and the stream walking into it | 50 | 13.0 | 2/5 | 0.45 | GOAL 5 | 44.4 |
| 7 | amended_1224_7_swcross_v11 | v11-like, ped stream crossing from the right/front at 6.3 m | 50 | 13.7 | 0/5 | 0.60 | GOAL 5 | 30.7 |
| 8 | amended_1224_8_crossstream_v4bc7 | Crossing-stream type | 50 | 12.2 | 2/5 | 0.47 | GOAL 5 | 55.2 |
| 9 | amended_1224_9_pinned_v4bc7 | Pinned-in-a-cluster type | 50 | 12.2 | 3/5 | 0.36 | GOAL 4 TIMEOUT 1 | 72.7 |
| 10 | amended_1224_10_boxedin_bc4v3bc8 | Dithering/boxed-in type | 50 | 12.1 | 4/5 | 0.50 | GOAL 5 | 81.5 |

**Overall: 18 of 50 episodes with contact (36%).**

Clips: clips/ (one per contact episode, 18). Full labelled video: OneDrive full/. Nothing replaced: stages 4 and 7 had 0/5 but min 0.61/0.60 m (< 0.7 m).
