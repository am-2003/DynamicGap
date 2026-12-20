## il_crowd_v1 (hg_iwr_r14, 1 ep per stage)

| # | stage | type | peds | outcome | time to goal s | contacts | contact s | closest m | coll-free | max local crowd | rtf |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | il_crowd_v1_050p_cross_0 | 050p cross | 50 | timeout | - | 21 | 37.08 | 0.027 | no | 19 | 0.56 |
| 1 | il_crowd_v1_050p_oncoming_0 | 050p oncoming | 50 | goal | 89.0 | 9 | 43.23 | 0.155 | no | 21 | 0.57 |
| 2 | il_crowd_v1_050p_cluster_0 | 050p cluster | 50 | goal | 99.5 | 12 | 22.22 | 0.191 | no | 24 | 0.55 |
| 3 | il_crowd_v1_050p_mixed_0 | 050p mixed | 50 | goal | 65.0 | 4 | 31.35 | 0.004 | no | 23 | 0.56 |
| 4 | il_crowd_v1_075p_cross_0 | 075p cross | 75 | timeout | - | 25 | 47.31 | 0.014 | no | 23 | **0.29** |
| 5 | il_crowd_v1_075p_oncoming_0 | 075p oncoming | 75 | goal | 63.0 | 8 | 13.74 | 0.011 | no | 26 | **0.29** |
| 6 | il_crowd_v1_075p_cluster_0 | 075p cluster | 75 | goal | 92.0 | 21 | 43.26 | 0.004 | no | 30 | **0.28** |
| 7 | il_crowd_v1_075p_mixed_0 | 075p mixed | 75 | timeout | - | 40 | 91.21 | 0.004 | no | 30 | **0.29** |

| group | stages | goal | collision-free | cf rate | contacts mean (sum) | contact s mean | time to goal mean s | closest median m | max local crowd mean | rtf min-max | rtf < 0.5 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **all** | 8 | 5 | 0 | 0.0 | 17.5 (140) | 41.17 | 81.7 | 0.01 | 24.5 | 0.28-0.57 | 4 |
| 050p cluster | 1 | 1 | 0 | 0.0 | 12 (12) | 22.22 | 99.5 | 0.19 | 24 | 0.55-0.55 | 0 |
| 050p cross | 1 | 0 | 0 | 0.0 | 21 (21) | 37.08 | - | 0.03 | 19 | 0.56-0.56 | 0 |
| 050p mixed | 1 | 1 | 0 | 0.0 | 4 (4) | 31.35 | 65.0 | 0.0 | 23 | 0.56-0.56 | 0 |
| 050p oncoming | 1 | 1 | 0 | 0.0 | 9 (9) | 43.23 | 89.0 | 0.15 | 21 | 0.57-0.57 | 0 |
| 075p cluster | 1 | 1 | 0 | 0.0 | 21 (21) | 43.26 | 92.0 | 0.0 | 30 | 0.28-0.28 | 1 |
| 075p cross | 1 | 0 | 0 | 0.0 | 25 (25) | 47.31 | - | 0.01 | 23 | 0.29-0.29 | 1 |
| 075p mixed | 1 | 0 | 0 | 0.0 | 40 (40) | 91.21 | - | 0.0 | 30 | 0.29-0.29 | 1 |
| 075p oncoming | 1 | 1 | 0 | 0.0 | 8 (8) | 13.74 | 63.0 | 0.01 | 26 | 0.29-0.29 | 1 |

moments: 90 dense-crowd passes, 0 collision-free goals with max local crowd >= 5
