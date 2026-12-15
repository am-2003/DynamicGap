# Campaign hg_iwr_generalization_pedsim_vmax0.25_projop_off
Reference model for tests: `base_bc`. Scipy: yes.

## il_eval_v3_50ped_bottom_left
- `base_bc`: no finished episodes yet
- `hg_iwr_r14`: no finished episodes yet

## il_eval_v7_50ped_bottom_right
| model | episodes | success | timeouts | contacts_per_ep | any_contact | time_to_goal_s | path_m | closest_median_m | contacts_per_min | gap_switches_per_s | p_any_contact | p_closest | p_contacts | p_contacts_per_min | p_success | p_time |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base_bc | 142 | 1.0 | 0 | 2.93 | 0.831 | 46.7 | 29.5 | 0.281 | 3.76 | 1.05 |  |  |  |  |  |  |
| hg_iwr_r14 | 156 | 1.0 | 0 | 2.34 | 0.744 | 38.6 | 23.8 | 0.39 | 3.64 | 1.48 | 0.09 | 0.0012 | 0.034 | 0.67 | 1.0 | 0.0037 |

## il_eval_v10_50ped_bottom_right
- `base_bc`: no finished episodes yet
- `hg_iwr_r14`: no finished episodes yet

## il_eval_sg5_35ped_shelves
| model | episodes | success | timeouts | contacts_per_ep | any_contact | time_to_goal_s | path_m | closest_median_m | contacts_per_min | gap_switches_per_s | p_any_contact | p_closest | p_contacts | p_contacts_per_min | p_success | p_time |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base_bc | 134 | 0.978 | 3 | 2.31 | 0.716 | 61.4 | 40.6 | 0.434 | 2.21 | 0.99 |  |  |  |  |  |  |
| hg_iwr_r14 | 114 | 0.982 | 2 | 0.8 | 0.36 | 69.3 | 46.4 | 0.599 | 0.68 | 1.75 | 2.6e-08 | 1.6e-13 | 4.7e-10 | 1e-26 | 1.0 | 3.2e-05 |

## il_eval_sg7_35ped_shelves
- `base_bc`: no finished episodes yet
- `hg_iwr_r14`: no finished episodes yet

## All stages pooled
| model | episodes | success | timeouts | contacts_per_ep | any_contact | time_to_goal_s | path_m | closest_median_m | contacts_per_min | gap_switches_per_s | p_any_contact | p_closest | p_contacts | p_contacts_per_min | p_success | p_time |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base_bc | 276 | 0.989 | 3 | 2.63 | 0.775 | 53.8 | 34.8 | 0.384 | 2.89 | 1.02 |  |  |  |  |  |  |
| hg_iwr_r14 | 270 | 0.993 | 2 | 1.69 | 0.581 | 51.4 | 33.2 | 0.5 | 1.95 | 1.63 | 1.6e-06 | 4e-09 | 2.7e-07 | 3.4e-11 | 1.0 | 0.19 |
