# T009: Results so far for the 0.25 / filter-off campaign
Status: done
When: 2026-12-14 08:55 EST (host clock) on silverbolt

The container clock is 1 h behind the host (CST). Times from `repeat.log`/`campaign.log` are container time.

## Results
| stage | model | valid | success | timeouts | any_contact | contacts/ep | closest median (m) | time to goal (s) |
|---|---|---|---|---|---|---|---|---|
| v3_50ped_bottom_left | base_bc | 150 | 0.847 (127/150) | 23 | 128 (0.853) | 5.42 | 0.258 | 53.25 |
| v3_50ped_bottom_left | hg_iwr_r14 | 180 | 1.000 (180/180) | 0 | 164 (0.911) | 4.27 | 0.182 | 30.35 |
| v10_50ped_bottom_right | base_bc | 150 | 1.000 (150/150) | 0 | 116 (0.773) | 1.94 | 0.259 | 22.66 |
| v10_50ped_bottom_right | hg_iwr_r14 | 150 | 1.000 (150/150) | 0 | 55 (0.367) | 0.69 | 0.619 | 22.97 |
| sg7_35ped_shelves | base_bc (**running**, chunks 1-7 of 10) | 71 of 75 run | 1.000 (71/71) | 0 | 28 (0.394) | 2.21 | 0.619 | 58.98 |

- v10: hg_iwr_r14 has contact in about half as many episodes as base_bc (37 % vs 77 %), at the same time to goal.
- v3: hg_iwr_r14 has no timeouts and is faster, but has contact in slightly more episodes (91 % vs 85 %) and a
  smaller closest median. It has fewer contacts per episode (4.27 vs 5.42).
- sg7: no hg_iwr_r14 episodes yet (job 6/6), so nothing to compare.
- No significance test was run.

How it was computed: pooled over all `chunk*/*/metrics.csv`, same filter as `il_eval_repeat` totals (valid, not ABORTED).
The shared columns match the log lines below. Aborted episodes: 0 everywhere. Invalid episodes: 4, all in sg7.
Closest median = median over episodes of `min_ped_dist_m`. Time to goal = mean over episodes that reached the goal, so
base_bc's 23 v3 timeouts are not in its 53.25 s. "Contact" is the CSV's `collision`/`contacts`.

Last totals lines:
- v3 base_bc: `2026-12-14 01:16:56 TOTALS {"episodes_run": 150, "valid_episodes": 150, "aborted_episodes": 0, "collision_episodes": 128, "collision_rate": 0.8533, "success_rate": 0.8467, "timeouts": 23, "contacts_per_episode": 5.42, "mean_time_to_goal_s": 53.25, "min_ped_dist_m": 0.01}`
- v3 hg_iwr_r14: `2026-12-14 01:16:57 TOTALS {"episodes_run": 180, "valid_episodes": 180, "aborted_episodes": 0, "collision_episodes": 164, "collision_rate": 0.9111, "success_rate": 1.0, "timeouts": 0, "contacts_per_episode": 4.272, "mean_time_to_goal_s": 30.35, "min_ped_dist_m": 0.008}`
- v10 base_bc: `2026-12-14 03:06:49 TOTALS {"episodes_run": 150, "valid_episodes": 150, "aborted_episodes": 0, "collision_episodes": 116, "collision_rate": 0.7733, "success_rate": 1.0, "timeouts": 0, "contacts_per_episode": 1.94, "mean_time_to_goal_s": 22.66, "min_ped_dist_m": 0.015}`
- v10 hg_iwr_r14: `2026-12-14 04:57:57 TOTALS {"episodes_run": 150, "valid_episodes": 150, "aborted_episodes": 0, "collision_episodes": 55, "collision_rate": 0.3667, "success_rate": 1.0, "timeouts": 0, "contacts_per_episode": 0.693, "mean_time_to_goal_s": 22.97, "min_ped_dist_m": 0.055}`
- sg7 base_bc (running): `2026-12-14 07:54:24 chunk 7/10 exit 0 | so far: {"episodes_run": 75, "valid_episodes": 71, "aborted_episodes": 0, "collision_episodes": 28, "collision_rate": 0.3944, "success_rate": 1.0, "timeouts": 0, "contacts_per_episode": 2.211, "mean_time_to_goal_s": 58.98, "min_ped_dist_m": 0.011}`

`tail -3 ~/switch_to_shard1of2.log`:
```
231 python3 /root/arena_ws/src/planners/dynamic_gap/il_tools/il_eval_campaign /root/arena_ws/src/planners/dynamic_gap/il_tools/eval_plans/hg_iwr_generalization_vmax025_projoff.yaml --shard 1/2
234 python3 /root/arena_ws/src/planners/dynamic_gap/il_tools/il_eval_repeat base_bc /root/il_data/models/aditya_ewan_r0_retrain_seed2 --stage il_eval_v10_50ped_bottom_right --from-suite il_eval_heldout_v2.yaml --episodes 150 --chunk 30 --port 11312 --out /root/share/evals/pedsim_vmax0.25_projop_off/repeat_v10_50ped_bottom_right_base_bc
2026-12-14 02:21:56 switch finished
```

## Done
- Read the five `repeat.log` files, the campaign log, the chunk launch logs and the switch log, and pooled the metrics.
- The pooling script ran in the container from stdin and wrote no files. Nothing was started, stopped, moved or deleted.

## Problems / needs
- Nothing needed from a person.
- **sg7 planner crashes:** `move_base_flex` died (exit code -11, segfault) in 4 of 7 finished chunks (1, 4, 6, 7), and those
  chunks ended early with 11, 12, 4 and 3 of 15 episodes. Each has one INVALID episode (TIMEOUT with 81-103 s planner
  stall), which is dropped. So sg7's 100 % success and 0 timeouts do not count these 4 crashes.
- v3 hg_iwr_r14 had one such crash too (first chunk 5, no episodes, rerun as `chunk05_retry1797228915`; see T008).
  No `metrics.csv` came from it, so it is not in the table either. v10 had no invalid or missing episodes.
- sg7 base_bc will need top-up chunks: chunks 8-10 can add at most 45, so at most 116 valid, below `min_valid` 130.
  At the rate so far (71 valid in about 2.9 h) 130 would take roughly 2.5 h more, then hg_iwr_r14 on sg7 starts.
- The campaign is running normally: chunk 8/10 started 07:54:24 container time.
