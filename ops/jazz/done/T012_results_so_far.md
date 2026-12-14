# T012: Results so far for the 0.25 / filter-off campaign
Status: done
When: 2026-12-14 08:48 EST (07:48 container clock, CST) on jazz

## Done
- Read the last `so far:` / `TOTALS` line of both `repeat_*` folders on this PC.
- Pooled all `chunk*/*/metrics.csv` per folder in the container, using the filter from `il_eval_repeat`'s `totals()` (`valid == True` and `result != ABORTED`). My numbers match the log lines.
- `~/switch_to_shard1of2.log` does not exist on jazz, so there is nothing to tail.
- Read-only: nothing was started, stopped, moved or deleted.

## Results

| stage | model | valid | success | timeouts | any_contact | contacts/ep | closest median (m) | time to goal (s) |
|---|---|---|---|---|---|---|---|---|
| v7_50ped_bottom_right | base_bc (finished) | 142 | 142/142 (100%) | 0 | 118 (83.1%) | 2.93 | 0.281 | 46.7 |
| v7_50ped_bottom_right | hg_iwr_r14 (**partial**, 2 of 5 chunks) | 31 | 31/31 (100%) | 0 | 23 (74.2%) | 2.48 | 0.377 | 38.0 |

- "Closest median" is the median over episodes of `min_ped_dist_m`.
- "Success" means the goal was reached; it does not mean contact-free.
- hg_iwr_r14 looks better on contacts, distance and time, but it has only 31 episodes and I ran no significance test. Don't conclude from it yet.

Last log lines (container clock):
- base_bc: `2026-12-14 05:55:40 TOTALS {"episodes_run": 144, "valid_episodes": 142, "aborted_episodes": 0, "collision_episodes": 118, "collision_rate": 0.831, "success_rate": 1.0, "timeouts": 0, "contacts_per_episode": 2.93, "mean_time_to_goal_s": 46.75, "min_ped_dist_m": 0.003}`
- hg_iwr_r14: `2026-12-14 07:23:22 chunk 2/5 exit 0 | so far: {"episodes_run": 33, "valid_episodes": 31, "aborted_episodes": 0, "collision_episodes": 23, "collision_rate": 0.7419, "success_rate": 1.0, "timeouts": 0, "contacts_per_episode": 2.484, "mean_time_to_goal_s": 38.04, "min_ped_dist_m": 0.053}`

Progress: jazz runs shard 2/2 (4 jobs). Job 1 is done and job 2 (hg_iwr_r14 on v7) is running, in chunk 3/5. No sg5 shelves folders exist yet.

## Problems / needs
- **move_base_flex has died in all 3 hg_iwr_r14 chunks so far**, against 2 of 6 for base_bc:

| model | chunk | valid episodes | crash (container clock) |
|---|---|---|---|
| base_bc | 1 | 15 | 00:45 |
| base_bc | 5 | 7 | 04:08 |
| hg_iwr_r14 | 1 | 11 | 06:09 |
| hg_iwr_r14 | 2 | 20 | 06:45 |
| hg_iwr_r14 | 3 (running) | not written yet | 07:29, 6.5 min after the chunk started |

- Chunk 3 was still running at 07:48, but `il_eval_repeat` will not count its episodes after the crash.
- At this rate hg_iwr_r14 will need top-up chunks to reach `min_valid: 130`. The plan allows at most 10 extra, so it could end short of 130.
- The interrupted episodes are dropped as invalid, not counted as failures. The 100% success rates therefore exclude crashes, and the two models are affected unequally.
- I did not look into the cause of the crashes (outside this task). Suggested follow-up: a read-only task to check the `launch.log` of hg_iwr_r14 chunks 1-3 around the crash times.
- Nothing needs a person right now.
