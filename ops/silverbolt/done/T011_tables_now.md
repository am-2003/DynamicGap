# T011: paste the shard 1/2 comparison (read-only)
Status: done
When: 2026-12-14 18:10 EST (host clock) on silverbolt

Shard 1/2 is finished. sg11 base_bc is running but has no `so far:` line yet (details below).
Times from the logs are container time (CST, 1 h behind the host).

## Results
### comparison.md (full, unchanged; md5 `f65e3d6e737392581edb4b3fbebf12b7`)
```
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
```

### Chunks and move_base_flex crashes (exit code -11)
| stage | model | chunks run | chunks with exit -11 | which chunks | episodes run / valid |
|---|---|---|---|---|---|
| v3_50ped_bottom_left | base_bc | 5 | 0 | - | 150 / 150 |
| v3_50ped_bottom_left | hg_iwr_r14 | 7 (6 + 1 retry) | 1 | 5 (first try) | 180 / 180 |
| v10_50ped_bottom_right | base_bc | 5 | 0 | - | 150 / 150 |
| v10_50ped_bottom_right | hg_iwr_r14 | 5 | 0 | - | 150 / 150 |
| sg7_35ped_shelves | base_bc | 12 (10 + 2 top-up) | 6 | 1, 4, 6, 7, 11, 12 | 139 / 133 |
| sg7_35ped_shelves | hg_iwr_r14 | 14 (10 + 4 top-up) | 8 | 2, 3, 4, 6, 7, 9, 12, 13 | 150 / 142 |
| sg11_50ped | base_bc (running) | 0 finished, chunk 1/5 running | 0 so far | - | - |

- Counted from `move_base_flex ... has died ... exit code -11` in each chunk's `launch.log`. `repeat.log` says `exit 0`
  for all of these chunks, so it does not show the crashes.
- v7 and sg5 are "no finished episodes yet" in the comparison because they were handed to jazz (T007).

### sg11 base_bc, last `so far:` line
There is none: it is only written when a chunk ends, and chunk 1/5 is still running. The whole `repeat.log`:
```
2026-12-14 16:31:11 base_bc: 5 x 30 episodes of il_eval_sg11_50ped (il_eval_sg11_50ped_x30.yaml), port 11312, model /root/il_data/models/aditya_ewan_r0_retrain_seed2
2026-12-14 16:31:11 chunk 1/5 starting
16:31:11 base_bc: launching (30 episodes, display :94)
```
Progress from `episodes.csv` at 18:10 host time: 24 of the 30 episodes in chunk 1 done, the 25th running, about 1.5 min
each. The chunk should end around 18:20 host time, then the first `so far:` line appears.

## Done
- Read the comparison, campaign log, `repeat.log` files, chunk `launch.log` files and `metrics.csv` files.
- Read-only: nothing was started, stopped, moved or changed.

## Problems / needs
- Nothing needed from a person.
- **sg7 success rates leave out the crashes.** Each of the 14 sg7 crash chunks has one invalid episode (TIMEOUT or ABORTED),
  and it is dropped. So "success 1.0, timeouts 0" for both models is over valid episodes only. The crash rate is similar
  for both: 6 in 139 episodes (4.3 %) for base_bc, 8 in 150 (5.3 %) for hg_iwr_r14.
- The v3 hg_iwr_r14 crash left no `metrics.csv`. The chunk was rerun, so no episode from it is in the table.
- "All stages pooled" covers only v3, v10 and sg7, with different episode counts per stage and model. It will change once
  jazz's v7 and sg5 are merged in.
