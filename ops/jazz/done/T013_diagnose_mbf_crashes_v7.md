# T013: why does move_base_flex die in every hg_iwr_r14 chunk on v7?
Status: done (read-only; nothing in the campaign was touched, it is still running)
When: 2026-12-14 09:33 EST on jazz (container clock = EST - 1 h)

**Short version**
- **One cause for all 5 crashes:** a segfault (SIGSEGV, exit -11) at the same instruction in `libmbf_abstract_server.so`. It reads an empty `get_path` goal handle.
- **Most likely a thread race in move_base_flex**, not the model. Two threads use the same `get_path` client without a lock. The code and timing fit, but there is no core dump to prove it.
- **It is not specific to hg_iwr_r14.** base_bc and plain DynamicGap (T005) crash at the same address, and in the 0.5 campaign both models crashed about equally often.
- **Bias: probably small.** The main cost is lost episodes and time.

## Results
### 1-2. Crashes on v7 (vmax 0.25, filter off)
| model | chunk | crash, container clock (EST) | exit | kernel: fault address, code offset | episode | time into episode (wall) | valid episodes before |
|---|---|---|---|---|---|---|---|
| base_bc | 1 | 00:44:26 (01:44:26) | -11 | `0x10`, `4109de` | 15 | 4.9 s | 15 |
| base_bc | 5 | 04:07:21 (05:07:21) | -11 | `0x10`, `4109de` | 7 | 1.7 s | 7 |
| hg_iwr_r14 | 1 | 06:08:45 (07:08:45) | -11 | `0x10`, `4109de` | 11 | 39.3 s | 11 |
| hg_iwr_r14 | 2 | 06:44:34 (07:44:34) | -11 | `0x10`, `4109de` | 20 | 12.8 s | 20 |
| hg_iwr_r14 | 3 (running) | 07:28:52 (08:28:52) | segfault per kernel; not in `launch.log` yet | `0x10`, `4109de` | 5 | 8.5 s | 5 expected, metrics not written |

- **Same signature every time, but not the same episode.** The episode index, seed and time into the episode all differ. The scenario is always `0_50ped_middle_start_v7.json`, the only one in this stage.
- **The planner prints nothing before dying.** There is no exception or assertion, its stdout log is empty, and it has no log file of its own. `launch.log` only has:
  `[rto/move_base_flex-5] process has died [pid 564364, exit code -11, cmd .../mbf_costmap_nav ...]` (hg chunk 1; the others are the same apart from the pid).
  The lines just before it are the usual one-time `Characters replaced when decoding message` messages.
- Kernel line (hg chunk 1): `mbf_costmap_nav[1697172]: segfault at 10 ip ... error 4 in libmbf_abstract_server.so[4109de,...]`
- `4109de` resolves to `boost::shared_ptr<CommStateMachine<GetPathAction>>::operator->()`, so the handle's list entry was empty.
- No core dumps were found on the host.

### Likely cause
- `task_generator` republishes the goal every 0.25 s (`robot_manager.py:113`). The relay sends each one on as a new `move_base` goal, so `MoveBaseAction::start()` calls `get_path.sendGoal()` 4 times a second.
- `MoveBaseAction::replanningThread()` uses the same client at 5 Hz (`planner_frequency: 5.0`): `sendGoal`, `getState`, `getResult`.
- `sendGoal()` first empties the shared handle. `getState()` checks the handle and then uses it, with no lock covering both steps. If the other thread empties it in between, the result is this crash.
- **Timing fits:** in all 4 readable bags, the last plan before the crash is within 5 ms of a goal message. I did not measure how often that happens without a crash, so this supports the explanation but does not prove it. Chunk 3's bag is still being written and could not be read.

### 3. The 0.5 campaign
"Crashed" means exit -11. Chunks interrupted by the operator are left out.

| stage | PC | base_bc crashed / chunks | base_bc valid | hg_iwr_r14 crashed / chunks | hg_iwr_r14 valid |
|---|---|---|---|---|---|
| v3 50ped | jazz | 3 / 7 | 144 | 0 / 5 | 150 |
| v7 50ped | silverbolt | 2 / 6 | 137 | 3 / 6 | 137 |
| v10 50ped | jazz | 0 / 5 | 150 | 0 / 5 | 150 |
| sg5 shelves | silverbolt | 12 / 19 | 144 | 10 / 16 | 142 |
| sg7 shelves | jazz | 6 / 13 | 140 | 8 / 12 | 137 |
| sg10 shelves | jazz | 7 / 7 | 0 | not run | - |

- **Without sg10: base_bc 23 crashes, hg_iwr_r14 21** (Fisher p = 0.88 per episode attempted).
- The jazz crashes on v3 and sg7 have the same kernel signature as today's. From jazz I can only see exit -11 for silverbolt, not its kernel log.
- **sg10 is a different bug:** a null read at `1b0fdc` in `libmbf_costmap_server.so`, before any episode finished.

### 4. Host
- **Memory is fine:** 24 GiB of 31 GiB available, 245 MiB swap used. No OOM kills in the kernel journal since 7 Dec.
- `dmesg` is not permitted; `journalctl -k` works without sudo.
- Load average 5.8-6.8. CPU load could change the timing of a race, but I found no sign that it is the cause.
- RViz also segfaults (`libOgreMain`), mostly around relaunches. That is separate.

## Could it bias the comparison?
- **No evidence that it favours a model.** On v7 now it is 3 crashes in 39 episodes for hg_iwr_r14 against 2 in 144 for base_bc (p = 0.07, counting chunk 3 as 5 valid + 1 crash). That is suggestive but not significant, and v7 at 0.5 was 3 against 2.
- **Small bias towards short episodes:** a crash is more likely in a longer episode, and that episode is dropped. This affects both models, and slightly flatters whichever has the longer episodes (base_bc here).
- Crashed episodes are marked invalid and not counted as failures. Report crash counts next to the success rates.
- **Main cost:** after a crash the chunk keeps running without a planner, mostly through 120 s timeouts (13 to 67 min in the four finished chunks). sg5, next on jazz, crashed in over half its chunks at 0.5, so `min_valid: 130` may need many top-ups (limit 10).

## Suggested fix (not applied)
1. **Let this campaign finish unchanged.** Changing the planner midway would mix two setups.
2. **Proper fix, before the next campaign:** in `move_base_action.cpp`, guard all use of the action clients with one mutex (`start`, `cancel`, the callbacks and the replanning thread), not held while waiting for a result. Needs a rebuild on both PCs and a soak test on sg5, which crashes most often.
3. **Config workaround:** `planner_frequency: 0.0` in `configs/mbf/move_base_params.yaml` turns the replanning thread off. The 4 Hz goals would still trigger replanning, but less often, so behaviour may change. Use it for both models or neither.
4. **Save time:** have `il_eval_model` end the chunk once it logs `move_base_flex is gone`. This does not change any valid episode.

## Problems / needs
- Nothing needs a person now. Someone should choose between fixes 2 and 3 before the next campaign.
- To prove the race, a core dump or a run under gdb would be needed.
- I left small scratch files in `/tmp/t013_*` (host and container), as the rules forbid deleting. Reading the bags ran at low priority for about 10 min alongside the running chunk, after its crash, so no valid episode was affected.
