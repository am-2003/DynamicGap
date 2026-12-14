# T007: why do some snapshot pedestrians not move?
Status: done
When: 2026-12-13 22:34-22:50 EST on jazz

**Short version**
- **The still pedestrians are almost certainly not real: they are old circles that RViz never erases.** When a stage has fewer pedestrians than the one before, DynamicGap's pedestrian display leaves the extra circles frozen on screen.
- This starts at `il_snapshots_v1_27`, where the count drops from 50 to 35. **15 frozen pedestrians** stay on screen until the count returns to 50 at `il_dgap_fail_v1_00`.
- In the simulator no pedestrian stood still, neither in the 10-stage check nor in Aditya's own run (41 stages analysed).
- The fix is in DynamicGap's `AgentVisualizer.cpp`, **not** in `il_snapshot_lib.py` or the suites.
- **Separate, real bug in `il_snapshot_lib.py`:** about half the pedestrians turn round and walk back to where they came from, and a few circle on the spot. This one needs the library fixed and the suites regenerated.
- **To confirm with Aditya:** were the still ones in stages 28-40 of the 49? If he saw them earlier, the circling pedestrians are the likelier explanation.

## Done
- Nothing was running before I started, and nothing is running now. `VMAX` is 0.25. No code or existing suite was changed.
- **Step 1:** checked all 49 scenario files (2255 pedestrians). Full table: `ops/jazz/T007_ped_table.csv`.
- **Step 2:** read the task generator and pedsim code.
- **Step 3:** ran stages 00-09 with plain DynamicGap; all 10 were recorded.
- **Not in the task:** ran stages 26-28 as well, because stages 00-09 all have 50 pedestrians and cannot show the problem. I ran them twice; the first time my marker recorder attached too early and caught nothing.
- **Not in the task:** analysed the pedestrian data the benchmark saved during Aditya's last run (`dgap_26-12-13_21-17-42`).

## Results
### Still pedestrians per stage
"Still" means speed below 0.05 m/s for more than 5 s. "Circling" means staying within 0.5 m for 5 s while walking.

| Stages | Pedestrians | Still in the simulator | Circling | Frozen circles in RViz |
|---|---|---|---|---|
| `il_snapshots_v1_00`-`09` (live check) | 50 | **0 in every stage** | 8: five in 02, one in 07, two in 09 | 0 (count never drops) |
| `il_snapshots_v1_27`, `28` (extra live run) | 35 | not analysed | not analysed | **15 in each** |
| `il_snapshots_v1_00`-`39` + `il_dgap_fail_v1_00` (Aditya's run) | 50, then 35 from stage 27 | **0 in every stage** | 34 of 1855 | 15 expected in each of 27-39 (not recorded, worked out from the counts) |

- In the live check no pedestrian went below 0.05 m/s at any time.
- So there was nothing to match against the suspicious list from step 1.

### Cause of the frozen circles
- The pedestrian display switched on in `arena.rviz` is `/rto/pedestrian_histories`, drawn by `dynamic_gap/src/visualization/AgentVisualizer.cpp`. Each pedestrian is one circle plus 5 fading ones.
- Circles are numbered by their place in the list, have no lifetime (that line is commented out) and are never deleted. With 35 pedestrians only numbers 0-209 are redrawn, so 210-299 keep their last position.
- **Measured:** messages went from 300 to 210 circles at stage 27, with no delete commands. Applying RViz's rules to the recording leaves 50 pedestrians on screen with 35 alive. The 15 extra moved 0.000 m through stages 27 and 28. I did not take a screenshot.
- They are only drawn. The planner rebuilds its own pedestrian list on every message. In the side recording (stages 05-09 and the end of 04), the simulated bodies followed pedsim, apart from the instant of each reset.

### Pedsim behaviour (step 2)
- **`waypoint_mode` 1 is RANDOM, not loop** (0 is LOOP). After each arrival it picks any other waypoint at random. It never stops at the end.
- The first destination is always `waypoints[0]`.
- **First waypoint equal to the spawn:** it counts as reached at once (0.3 m radius), then the random pick follows.
- **Two equal waypoints:** the pedestrian does not stop; it shuttles or circles there.
- **Unreachable waypoint:** goals inside walls are moved to the nearest free cell. If no path exists, it stands still for about 3 s, then takes another waypoint. That is the one way to stand still that I found for these settings, and it never showed up in the data.

### Second bug: walking backwards and circling
- `agent_entry` writes `[spawn, next, previous]`. The spawn is used up immediately, then pedsim picks `next` or `previous` at random.
- **Measured** (pedestrians whose waypoints are more than 0.5 m apart): 137 of 276 went to `previous` first in the live check, and 781 of 1477 in Aditya's run.
- Because the spawn stays in the list, a pedestrian whose previous waypoint is close to its spawn can shuttle between the two. All 8 circling ones in the live check did this.
- The templates have only two waypoints, so there random simply alternates and the problem does not appear.
- Also: pedestrians do not spawn standing, as the library's docstring says. They start at walking speed facing +x and turn at up to 1 rad/s, so some need up to 3 s to face the right way.

### Static check (step 1)
- All 2255 pedestrians use mode 1 and have 3 waypoints, the first equal to the spawn. Mode and waypoints match their templates.
- No spawn or waypoint is in a wall or within 0.35 m of one.
- None was standing in its snapshot (slowest 0.129 m/s).

| Suspicious | Where |
|---|---|
| Two waypoints within 0.3 m of each other | 193 pedestrians: all of `il_snapshots_v1_00`, `01`, `32`, `36`, and a few in other stages |
| Both template waypoints identical, so it can only circle | `agent40` in `il_snapshots_v1_34`-`39` (from `smartgap_scenario8`) |
| Next waypoint inside a shelf | `agent19` and `agent20` in `il_snapshots_v1_34`-`39` |
| Spawn inside a shelf | `28` agent5, `29` agent3, `35` agent1, `37` agent1, `39` agent2 and agent20 |
| Spawns closer than 0.7 m to each other | 190 pairs, closest 0.04 m; pedsim pushes them apart |

## Recommended fixes (none applied)
1. **Frozen circles**, in `AgentVisualizer::drawPedestrianHistories`, before the loop. Needs a rebuild on both PCs.
   ```cpp
   visualization_msgs::Marker clear;
   clear.action = visualization_msgs::Marker::DELETEALL;
   pedHistoryMarkerArray.markers.push_back(clear);   // same message, so no flicker
   ```
   Until then: press **Reset** in RViz when stage 28 of 49 starts, or put the 35-pedestrian stages first in the suite.
2. **Walking backwards**, in `il_snapshot_lib.py`, `agent_entry`: leave the spawn out of the list when there is a source, then regenerate both suites.
   ```python
   entry["waypoints"] = [point(w[0], w[1]) for w in rest]   # was [spawn] + [...]
   ```
   - With two waypoints, pedsim then goes to `next` first and alternates, as in the templates. Not tested.
   - `next_waypoint_index` and `build_scenario` need no change for this. I did not check the recorded next waypoint against each pedestrian's walking direction.
   - Do not switch to mode 0 instead: pedestrians would then keep returning to the spawn point.
3. **Optional:** give `agent40` a second waypoint in `smartgap_scenario8`, and move the spawns and waypoints that are inside shelves.

## Problems / needs
- **Decision for Aditya:** apply fixes 1 and 2? Fix 2 changes how the crowd moves, so results on the current suites will not be comparable with the new ones.
- RViz crashed (segfault) around the launches and ends of these runs, as in T005. `mbf_costmap_nav` also logged a trap at the 22:35:55 relaunch. All three runs still finished.
- Left in place:
  - Temporary suites: `il_snapshots_v1_first10.yaml` and `il_snapshots_v1_t007_26to28.yaml`
  - Recordings in `/root/il_data/dgap_auto_test/il_gap_selection/`: `dgap_26-12-13_21-35-55_il_snapshots_v1_00` (10 stages), `dgap_26-12-13_21-42-19_il_snapshots_v1_26` and `dgap_26-12-13_21-45-17_il_snapshots_v1_26` (stages 26-28)
  - Side recordings in `/root/il_data/dgap_auto_test/`: `T007_side_flatland.bag` and `T007c_side_markers.bag` (the frozen-circle evidence). `T007b_side_markers.bag` is the failed one; ignore it.
  - Analysis scripts: `/tmp/t007_*.py` in the container
