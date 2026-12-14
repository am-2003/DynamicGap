# T011: Results so far for the 0.25 / filter-off campaign
Status: done
When: 2026-12-14 01:57 EST (host clock) on jazz

**No results on jazz yet: no chunk has finished.** The first chunk is still open, and its planner crashed at
01:44 EST, so it should give about 15 valid episodes instead of 30.

The container clock is 1 h behind the host (CST). Log lines below are in container time, everything else is EST.

## Results
| stage | model | valid | success | timeouts | any_contact | contacts/ep | closest median (m) | time to goal (s) |
|---|---|---|---|---|---|---|---|---|
| v7_50ped_bottom_right | base_bc (chunk 1/5 running) | - | - | - | - | - | - | - |

- This is the only `repeat_*` folder. Not started yet: v7 hg_iwr_r14, sg5 base_bc, sg5 hg_iwr_r14.
- `repeat.log` has no `so far:` or `TOTALS` line, and there is no `metrics.csv`. The whole log:
```
2026-12-14 00:22:07 base_bc: 5 x 30 episodes of il_eval_v7_50ped_bottom_right (il_eval_v7_50ped_bottom_right_x30.yaml), port 11312, model /root/il_data/models/aditya_ewan_r0_retrain_seed2
2026-12-14 00:22:07 chunk 1/5 starting
00:22:07 base_bc: launching (30 episodes, display :91)
00:45:28 base_bc: move_base_flex is gone, the remaining episodes are not valid
```
- `~/switch_to_shard1of2.log` does not exist on jazz.

### Chunk 1 so far (from `episodes.csv`, not scored)
- Episodes 0-14 ended before the crash. Each took less than the 120 s limit (sim time), so none looks like a timeout.
  Success and contacts are only computed when the chunk ends.
- The planner went away at 01:44:27, about 6 s into episode 15. Episodes 15-17 then ran to the full 120 s without a
  planner, and 18 was running at the last check. These should be marked invalid, not counted as timeouts.

## Done
- Read `repeat.log`, `episodes.csv`, the launch and ROS logs and the campaign status. With no `metrics.csv`, there
  was nothing to pool, so no totals were computed.
- Nothing was started, stopped, moved or deleted.

## Problems / needs
- **Nothing needed from a person.** The campaign is still running and goes on to chunk 2 by itself.
- **Lost time:** the runner does not end a chunk when the planner dies. This one can sit until its time limit,
  73 min after launch, so about 02:35 EST. First totals should appear in `repeat.log` then.
- **Cause of the crash: not found.** I found no exit code or error message for `move_base_flex` in the launch or roslaunch
  logs. The old 0.5 campaign also lost the planner on v7, three times for each model, so it is not new to
  the 0.25 / filter-off setup.
- **Effect on the count:** if the other four chunks are complete, this job ends with about 135 valid episodes.
  More crashes could take it below the plan's minimum (130 in silverbolt's log), and the campaign then adds top-up chunks.
- Suggestion: repeat this task after 02:40 EST for chunk 1, or later today for more chunks.
