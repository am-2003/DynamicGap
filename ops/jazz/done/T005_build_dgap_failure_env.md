# T005: record plain DynamicGap, build the failure environment, self-test it
Status: done (every step ran, but the environment holds only **one** real contact failure, see below)
When: 2026-12-13 17:26-18:12 EST on jazz

**Short version**
- The timer fix works: launched detached, stages no longer stall.
- Plain DynamicGap rarely touches pedestrians in these scenarios: **1 contact in 20 episodes**, plus 1 episode where it wandered until the 120 s timeout.
- `il_dgap_fail_v1` has 9 stages: 1 contact and 8 "in_crowd". In the self-test DynamicGap made contact in **1 of 9** (the contact stage) and reached the goal in 8 of 9. **As built, it is mostly a "crowded start" set, not a "DynamicGap fails" set.** I suggest deciding on this before driving it.
- The planner (`mbf_costmap_nav`) **segfaulted silently** during step 1. The benchmark carried on and still reported success.

## Done
- **Checks:** `Pedsim.VMAX` 0.25 and dgap `projection_operator: false` before starting; `/ped_vmax` 0.25, `man_gap` false and learned scorer false confirmed on the running recording.
- **Step 0:** tools updated from `snapshot_tool` (`96b2d60`), 14 tests OK, branch still `dagger`. xhost set.
- **Step 1:** `il_snapshots_v1`, detached: the benchmark went through all 40 stages in 14 min.
- **Step 2:** `il_dgap_record_v1.yaml` created (v2, v4, v6, v8 x 5, timeout 120).
- **Step 3:** 20 of 20 episodes recorded in 18 min, no planner crash.
- **Step 4:** fewer than 10 contacts, so in_crowd events were added as the task says.
- **Step 5:** 9 of 9 self-test episodes recorded, no planner crash.
- Nothing is running now.

## Results
### Step 1: timer fix
- Both endings (goal and 15 s timeout) advance to the next stage, so T004's fix is confirmed. The old `-it` launch was not re-run.
- **Only the first 27 stages are valid: 22 goal, 5 timeout.** The planner crashed during stage 28 (17:36:40). From then on the robot drove blindly on its last velocity command: stages 28-40 gave 11 timeouts and 2 chance "goals".

### Recording (plain DynamicGap, 20 episodes)
| Scenario | Goal | Timeout | Contacts |
|---|---|---|---|
| v2 bottom right | 5 | 0 | 0 |
| v4 top right | 4 | 1 | 0 |
| v6 bottom left | 5 | 0 | 1 |
| v8 top left | 5 | 0 | 0 |
| **Total** | **19** | **1** | **1 (0.05 per episode)** |

- Contact: episode 11 (v6), 21.6 s after the reset, 1.5 s long, closest 0.43 m.
- Timeout: episode 7 (v4). The robot kept moving for 120 s around the bottom-right corner while its goal was top right, never closer than 10.7 m. The tool does not detect this kind of failure, so it is not in the suite.
- Other close passes: 0.68-0.75 m in 9 episodes. The first 1.5 s after a reset, which the tool skips, has no contacts either.
- Events: 1 contact, 9 in_crowd, 58 near_crowd.
- Snapshots: 9 (1 contact + 8 in_crowd; two in_crowd events in episode 6 were within 8 s, so one was skipped).

### Suite `il_dgap_fail_v1` (9 stages, 1 episode each, 15 s, 50 peds, no static obstacles) and self-test
All goals were moved to 6.0 m from the start.

| Stage / file `il_dgap_fail_v1_NN.json` | Source | Made from | Original goal distance | Self-test | Time | Closest ped | Contact |
|---|---|---|---|---|---|---|---|
| 00 | v4 | in_crowd | 6.8 m | goal | 9.0 s | 1.15 m | no |
| 01 | v4 | in_crowd | 8.9 m | goal | 8.0 s | 1.09 m | no |
| 02 | v4 | in_crowd | 6.3 m | goal | 11.0 s | 0.64 m | no |
| 03 | v4 | in_crowd | 9.2 m | goal | 8.0 s | 1.25 m | no |
| 04 | v6 | **contact** | 8.0 m | goal | 15.0 s | 0.40 m | **yes**, at 8.5 s, 1.7 s long |
| 05 | v6 | in_crowd | 11.4 m | goal | 10.5 s | 0.92 m | no |
| 06 | v6 | in_crowd | 12.5 m | **timeout** (1.4 m from goal at best) | 15.5 s | 0.69 m | no |
| 07 | v8 | in_crowd | 14.9 m | goal | 11.0 s | 0.67 m | no |
| 08 | v8 | in_crowd | 14.1 m | goal | 9.0 s | 1.05 m | no |

- **Contact again: 1 of 9 (11%).** Goal 8, timeout 1.
- The one contact snapshot did reproduce a contact, but that is a single run of a single snapshot.
- in_crowd snapshots start at the event's peak, not 3 s before it, so there is little lead-up.

### Paths
- Recording: `/root/il_data/dgap_auto/il_gap_selection/dgap_26-12-13_16-41-23_il_small_v2_50ped_bottom_right`
- Self-test: `/root/il_data/dgap_auto_test/il_gap_selection/dgap_26-12-13_17-07-04_il_dgap_fail_v1_00`
- Each folder also has a small extra session with no episodes (`2026-12-13_16-41-21`, `2026-12-13_17-07-02`), from the launch before the benchmark relaunches itself. Ignore them.
- Snapshots: `/root/share/snapshots_dgap_fail`
- Moments: `/root/share/crowd_moments_dgap` and `_test`. `_incrowd` is an identical copy from the second extraction, written separately so nothing was overwritten.
- In this repo: `ops/jazz/moments_dgap_record_v1.csv`, `ops/jazz/moments_dgap_fail_v1_selftest.csv`

## Problems / needs
- **Decision for Aditya: is this suite good enough to drive?** To get real failures I suggest recording more plain DynamicGap first. At about 1 contact per 20 episodes (a rough rate from one event), 10 contacts needs around 200 episodes, about 3 h at this speed. Alternatives are harder or denser training scenarios, or also counting timeouts/wandering and close passes (< 0.7 m) as failures.
- **Planner crash:** kernel log: `mbf_costmap_nav[252921]: segfault at 10 ... in libmbf_abstract_server.so`. Cause not investigated. It happened once in the three runs (69 episodes), in the 40-stage run. Nothing restarts the planner or stops the benchmark. Past evals and collections could contain the same silent failure; I did not check them. Suggested: make the planner a required node, or stop when it disappears. For this task I checked every 10 s during steps 3 and 5 that it was alive.
- RViz also segfaults (`libOgreMain`) at the benchmark's relaunch and at the end of runs. It did not affect the recordings.
- The header comment in `il_dgap_fail_v1.yaml` says the snapshots came from MGS collection (`il_bc_snapshot_v1`). That text is fixed in `il_snapshot_suite` and is wrong here: they come from plain DynamicGap on `il_dgap_record_v1`. Not edited.
- The suite was not launched for driving.
