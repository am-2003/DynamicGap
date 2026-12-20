## il_kept_v2 (hg_iwr_r14, 1 ep per stage)

| # | stage | type | peds | outcome | time to goal s | contacts | contact s | closest m | coll-free | max local crowd | rtf |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | il_snapshots_v2_27 | smartgap_scenario6 | 35 | goal | 16.0 | 1 | 0.0 | 0.55 | no | 6 | 0.90 |
| 1 | il_snapshots_v2_28 | smartgap_scenario6 | 35 | timeout | - | 3 | 6.49 | 0.015 | no | 6 | 0.89 |
| 2 | il_snapshots_v2_29 | smartgap_scenario6 | 35 | goal | 21.0 | 0 | 0 | 0.724 | yes | 6 | 0.90 |
| 3 | il_snapshots_v2_31 | smartgap_scenario6 | 35 | goal | 24.0 | 3 | 10.62 | 0.392 | no | 6 | 0.90 |
| 4 | il_snapshots_v2_32 | smartgap_scenario6 | 35 | timeout | - | 1 | 0.84 | 0.486 | no | 4 | 0.90 |
| 5 | il_snapshots_v2_34 | smartgap_scenario8 | 35 | timeout | - | 3 | 2.02 | 0.498 | no | 5 | 0.75 |
| 6 | il_snapshots_v2_09 | 0_50ped_middle_start_v4 | 50 | timeout | - | 3 | 3.26 | 0.39 | no | 9 | 0.58 |
| 7 | il_snapshots_v2_12 | 0_50ped_middle_start_v6 | 50 | goal | 16.0 | 1 | 1.59 | 0.383 | no | 6 | 0.58 |
| 8 | il_snapshots_v2_13 | 0_50ped_middle_start_v6 | 50 | goal | 16.0 | 0 | 0 | 0.558 | yes | 6 | 0.58 |
| 9 | il_snapshots_v2_15 | 0_50ped_middle_start_v6 | 50 | goal | 20.0 | 2 | 4.41 | 0.064 | no | 6 | 0.58 |
| 10 | il_snapshots_v2_20 | 0_50ped_middle_start_v6 | 50 | goal | 20.5 | 0 | 0 | 0.662 | yes | 7 | 0.59 |
| 11 | il_snapshots_v2_22 | 0_50ped_middle_start_v8 | 50 | goal | 21.0 | 2 | 4.01 | 0.416 | no | 7 | 0.59 |
| 12 | il_dgap_fail_v2_04 | 0_50ped_middle_start_v6 | 50 | goal | 18.0 | 1 | 3.0 | 0.364 | no | 4 | 0.59 |
| 13 | il_dgap_fail_v2_06 | 0_50ped_middle_start_v6 | 50 | goal | 21.5 | 0 | 0 | 0.685 | yes | 10 | 0.58 |

| group | stages | goal | collision-free | cf rate | contacts mean (sum) | contact s mean | time to goal mean s | closest median m | max local crowd mean | rtf min-max | rtf < 0.5 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **all** | 14 | 10 | 4 | 0.29 | 1.43 (20) | 2.59 | 19.4 | 0.45 | 6.3 | 0.58-0.9 | 0 |
| 0_50ped_middle_start_v4 | 1 | 0 | 0 | 0.0 | 3 (3) | 3.26 | - | 0.39 | 9 | 0.58-0.58 | 0 |
| 0_50ped_middle_start_v6 | 6 | 6 | 3 | 0.5 | 0.67 (4) | 1.5 | 18.7 | 0.47 | 6.5 | 0.58-0.59 | 0 |
| 0_50ped_middle_start_v8 | 1 | 1 | 0 | 0.0 | 2 (2) | 4.01 | 21.0 | 0.42 | 7 | 0.59-0.59 | 0 |
| smartgap_scenario6 | 5 | 3 | 1 | 0.2 | 1.6 (8) | 3.59 | 20.3 | 0.49 | 5.6 | 0.89-0.9 | 0 |
| smartgap_scenario8 | 1 | 0 | 0 | 0.0 | 3 (3) | 2.02 | - | 0.5 | 5 | 0.75-0.75 | 0 |

moments: 13 dense-crowd passes, 4 collision-free goals with max local crowd >= 5
