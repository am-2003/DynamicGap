# Campaign hg_iwr_generalization_pedsim_vmax0.25_projop_off
Reference model for tests: `base_bc`. Scipy: yes.

## il_eval_v3_50ped_bottom_left
| model | episodes | success | timeouts | contacts_per_ep | any_contact | time_to_goal_s | path_m | closest_median_m | contacts_per_min | gap_switches_per_s | p_any_contact | p_closest | p_contacts | p_contacts_per_min | p_success | p_time |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base_bc | 150 | 0.847 | 23 | 5.42 | 0.853 | 53.3 | 33.3 | 0.258 | 5.11 | 1.02 |  |  |  |  |  |  |
| hg_iwr_r14 | 180 | 1.0 | 0 | 4.27 | 0.911 | 30.3 | 16.7 | 0.182 | 8.45 | 1.59 | 0.12 | 0.00048 | 0.34 | 4.1e-23 | 4.9e-09 | 4.4e-28 |

## il_eval_v7_50ped_bottom_right
- `base_bc`: no finished episodes yet
- `hg_iwr_r14`: no finished episodes yet

## il_eval_v10_50ped_bottom_right
| model | episodes | success | timeouts | contacts_per_ep | any_contact | time_to_goal_s | path_m | closest_median_m | contacts_per_min | gap_switches_per_s | p_any_contact | p_closest | p_contacts | p_contacts_per_min | p_success | p_time |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base_bc | 150 | 1.0 | 0 | 1.94 | 0.773 | 22.7 | 13.7 | 0.259 | 5.14 | 1.37 |  |  |  |  |  |  |
| hg_iwr_r14 | 150 | 1.0 | 0 | 0.69 | 0.367 | 23.0 | 14.4 | 0.619 | 1.81 | 1.57 | 1.2e-12 | 1.9e-15 | 8.3e-16 | 3e-22 | 1.0 | 0.053 |

## il_eval_sg5_35ped_shelves
- `base_bc`: no finished episodes yet
- `hg_iwr_r14`: no finished episodes yet

## il_eval_sg7_35ped_shelves
| model | episodes | success | timeouts | contacts_per_ep | any_contact | time_to_goal_s | path_m | closest_median_m | contacts_per_min | gap_switches_per_s | p_any_contact | p_closest | p_contacts | p_contacts_per_min | p_success | p_time |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base_bc | 133 | 1.0 | 0 | 1.88 | 0.414 | 58.0 | 38.2 | 0.613 | 1.94 | 0.8 |  |  |  |  |  |  |
| hg_iwr_r14 | 142 | 1.0 | 0 | 7.6 | 0.908 | 77.1 | 46.2 | 0.41 | 5.91 | 1.2 | 3.9e-19 | 2e-11 | 1.7e-24 | 8e-69 | 1.0 | 9e-31 |

## All stages pooled
| model | episodes | success | timeouts | contacts_per_ep | any_contact | time_to_goal_s | path_m | closest_median_m | contacts_per_min | gap_switches_per_s | p_any_contact | p_closest | p_contacts | p_contacts_per_min | p_success | p_time |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base_bc | 433 | 0.947 | 23 | 3.13 | 0.691 | 43.6 | 27.7 | 0.319 | 3.93 | 1.0 |  |  |  |  |  |  |
| hg_iwr_r14 | 472 | 1.0 | 0 | 4.14 | 0.737 | 42.1 | 24.9 | 0.349 | 5.9 | 1.37 | 0.12 | 0.56 | 7.5e-05 | 7e-31 | 3.2e-08 | 0.44 |
