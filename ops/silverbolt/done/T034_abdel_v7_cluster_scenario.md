# T034: Abdel's cluster scenario (Dean's v7), DynamicGap, 10 episodes
Status: needs-human. I stopped at step 2 as the task requires: silverbolt does not support `pedestrian_groups`, `group` or `spawn_in_formation`. Nothing was run, built or changed in the code.
When: 2026-12-24 15:28–15:34 EST on silverbolt

## Done
1. **Nothing was running:** the campaign is idle, and there is no roslaunch, rosmaster, il_eval, Xvfb, rviz, ffmpeg or gzserver in `il_aditya`.
2. **Scenario installed** (as a new file, with `cp -n`) to `/root/arena_ws/src/arena/simulation-setup/worlds/gru_learn/scenarios/dean_clusters_6x4_tight_sp0.65_v7.json`. That is the same folder that holds Ewan's `0_50ped_middle_start_v7/v11.json`.
   - md5 is `8b4aa0674882c98ccf05203de8376e92`, the same as the ops copy. A staging copy is in `~/il_share/t034/`.
3. **Code-path check (step 2):**
   - **(a) Per-agent `vmax`: supported.**
     - `TM_Scenario` keeps the whole JSON object as `extra`.
     - `pedsim_manager.py:379` sets `msg.vmax = Pedsim.VMAX(extra.get("vmax"))`. `lp()` returns the per-agent value if it is set, and otherwise the default VMAX, which is 0.25 (`constants.py:214`).
     - `scene_services.cpp:402-407` does `setVmax(ped.vmax)` and `vmaxDefault = getVmax()`. The exception is the `elder` type, which gets ×0.7.
     - The patched `ped_agent.cpp` (md5 `248032250af5ebd4c1bebdd48984a58a`) sets cruise speed to `0.90 * vmaxDefault`.
     - So I'd expect the wall at about 0.72 m/s and the others at about 0.225 m/s. This was **not** confirmed in a run.
   - **(c) `waypoint_mode` 0: supported.** It is passed from `pedsim_manager.py:448` to `scene_services.cpp:469` (`a->waypointMode`).
   - **(b) Groups: NOT supported.**
     - `grep -rI "pedestrian_groups|spawn_in_formation|lateral_spacing"` over all of `/root/arena_ws/src` finds nothing.
     - Nothing reads `extra["group"]` (the only hits are `group_talking_*`).
     - `pedsim_msgs/Ped.msg` has no group field.
     - Each agent is spawned on its own (`number_of_peds = 1`) at its exact `pos`. Pedsim's own `AgentGroup` code is only used for scene-file agent clusters, not for peds from the spawn service.
4. Because (b) is missing I did not run steps 3–5: no suite was written, no sim started, and nothing was scored, clipped or uploaded.

## Results
- Scenario md5 `8b4aa0674882c98ccf05203de8376e92`: 41 peds, 0 static obstacles. Map `gru_learn`, start (8,12), goal (19.5,12).
- **What the scenario would do on silverbolt as it stands:**
  - Spawn positions would still be in formation, because the JSON already gives each member its own offset `pos` (0.65 m apart).
  - After that, each ped walks on its own. All 4 members of a cluster share **one** waypoint list. For example, all of cluster_1 head for (2.0, 9.025), and all of wall_1 head for (29.0, 7.65).
  - So each cluster would fold into a single line at the leader's y, held apart only by social force, instead of moving as a block 2 m wide.
  - This is the part of Dean's layout that sets the gaps, so the run would not reproduce Dean's figure.
- `Pedsim.VMAX` is still 0.25. No other pedestrian-speed edits were found.

## Problems / needs
- **needs-human: a decision from Aditya or Abdel.** Choose one of these:
  1. Provide the task_generator / pedsim patch that implements `pedestrian_groups` / `group` / `spawn_in_formation` on Abdel's setup (sunstreaker?), with explicit permission to install and build it on silverbolt.
  2. Have Abdel or Dean provide a version of v7 where each member has its own waypoints (y shifted by its formation offset), so it works without group code.
  3. Explicitly accept running it as-is, with clusters collapsing into lines.
- Left in the container: the new scenario JSON, which is untracked in simulation-setup. Nothing else was changed.
