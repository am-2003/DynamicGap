# T008: Results so far for the 0.25 / filter-off campaign
Status: done
When: 2026-12-14 01:54 EST (host clock) on silverbolt

The container clock is 1 h behind the host (CST). Times from `repeat.log`/`campaign.log` are container time.

## Results
| stage | model | valid | success | timeouts | any_contact | contacts/ep | closest median (m) | time to goal (s) |
|---|---|---|---|---|---|---|---|---|
| v3_50ped_bottom_left | base_bc | 150 | 0.847 (127/150) | 23 | 128 (0.853) | 5.42 | 0.258 | 53.25 |
| v3_50ped_bottom_left | hg_iwr_r14 (30 more episodes running) | 150 | 1.000 (150/150) | 0 | 135 (0.900) | 4.26 | 0.182 | 30.31 |

- Pooled over all `chunk*/*/metrics.csv`, with the same filter as `il_eval_repeat` totals (valid, not ABORTED).
  Both folders had 0 aborted and 0 invalid episodes. The shared columns match the log lines below.
- Closest median = median over episodes of `min_ped_dist_m`. Time to goal = mean over episodes that reached
  the goal (127 for base_bc, 150 for hg_iwr_r14), so base_bc's 23 timeouts are not in its 53.25 s.
- No significance test was run. These are the only two `repeat_*` folders; the other stages have none on this PC.

Last totals lines:
- base_bc (finished):
  `2026-12-13 21:01:12 TOTALS {"episodes_run": 150, "valid_episodes": 150, "aborted_episodes": 0, "collision_episodes": 128, "collision_rate": 0.8533, "success_rate": 0.8467, "timeouts": 23, "contacts_per_episode": 5.42, "mean_time_to_goal_s": 53.25, "min_ped_dist_m": 0.01}`
- hg_iwr_r14 (running):
  `2026-12-14 00:45:34 chunk 5/6 exit 0 | so far: {"episodes_run": 150, "valid_episodes": 150, "aborted_episodes": 0, "collision_episodes": 135, "collision_rate": 0.9, "success_rate": 1.0, "timeouts": 0, "contacts_per_episode": 4.26, "mean_time_to_goal_s": 30.31, "min_ped_dist_m": 0.008}`
  (the log also has an older `TOTALS` line, and `totals.json` the same numbers, from 00:15:14 with only 120 episodes)

`tail -3 ~/switch_to_shard1of2.log` (the first of the three lines is blank):
```

2026-12-14 01:22:33 waiting for job 2: status.csv has 1 row(s), switching at 2
2026-12-14 01:52:34 still waiting (1 row(s)); 2026-12-14 00:15:15   120 valid < 130: top-up chunk 1 (180 episodes requested)
```

## Done
- Read both `repeat.log` files, pooled the metrics, read the switch log. Nothing was started, stopped, moved or deleted.
- The pooling script ran on the host, not in the container (same files through the share). It only reads;
  the script itself is `/tmp/t008.py` on the host.

## Problems / needs
- Nothing needed from a person.
- hg_iwr_r14's first chunk 5 gave no episodes: `move_base_flex` died (exit code -11, segfault) about 80 s after launch,
  in the first episode, and the run then sat until its time limit (about 73 min lost). That left 120 valid < 130,
  so the campaign added a top-up. The rerun is `chunk05_retry1797228915` and is complete.
  The crashed attempt is in none of the numbers above, so the 100 % success does not count that crash.
  base_bc had no planner crash.
- Chunk 6/6 started 00:45:34 container time (01:45 host) and was recording normally at 01:53 host. Earlier
  hg_iwr_r14 chunks took about 30 min, so job 2 should finish around 02:15 host, at about 180 episodes.
  The switch script is waiting for that.
