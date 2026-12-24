# T035 (silverbolt): 4 canonical 30 s scenarios from the summer DynamicGap video (Abdel's request)

Aditya authorised this. Abdel asked for canonical environments from the summer DynamicGap YouTube video
(https://www.youtube.com/watch?v=vt8YGjMHyBw), one per moment:
- **25:00** robot drives into a dense region and gets trapped
- **26:58** it got super dense
- **28:58** drove into an area that people were heading towards from opposite directions, getting boxed in
- **35:33** robot drove into a dead end
Each scenario must last **30 s** (timeout 30). No deletions, no changes to code repos; scripts in `ops/silverbolt/t035/`.

## Source data (already found)
The video is a screen recording of sunstreaker run `dgap_26-06-06_ped_50_3` (Abdel's ~/MGS_arena_has_issues, 6 June 2026),
copied to `gtonedrive:summer_dg_video_session/dgap_26-06-06_ped_50_3/` (70 files, 215 MB): `data.csv` (per-episode start, goal,
stage, path, time) and `dgap/gru_learn_scenario_<N>/{episode,odom,cmd_vel,start_goal,pedsim_agents_data,scan}.csv, params.yaml`.
`rclone copy` it to `~/il_share/t035/session/` (OneDrive config only).

## Timing anchor (read off the video's terminal)
At video **25:06** the task generator printed `Task Reset!` at **sim 143.865 s, wall 1780775126.75** (2026-06-06 15:45:26 EDT);
the previous resets were at sim 99.85 s (wall 1780775023.58) and 119.84 s (wall 1780775071.07). Real-time factor ≈ 0.42.
The screen recording is real time, so video time v maps to wall ≈ 1780775126.75 + (v − 25:06). Approximate wall times:
26:58 → +112 s, 28:58 → +232 s, 35:33 → +627 s (convert to sim time with the resets you find in episode.csv; the sim clock
may restart with each stage folder). Use the 99.85 / 119.84 / 143.865 reset sequence to identify the stage folder and episode.
Between 24:54 and 25:05 the robot is finishing the previous episode at a corner; the "trapped" behaviour is the episode that
starts at 25:06 (robot starts inside a crowd, gap-switch counter 241→249 over ~15 s with little progress). Confirm from odom
(robot nearly stationary / low progress) and peds within 1.5 m. For the other three moments, find the episode and the exact
time window from odom + pedsim data that matches the description (dense = most peds within 3 m; boxed in = peds approaching
from opposite sides closing the robot's gaps; dead end = robot drives toward a static obstacle/wall corner with no exit) and
report what you found at each.

## Build the scenarios
For each moment: snapshot at **t0 = ~5 s before the behaviour starts** (for 25:00: 0.5 s after the 143.865 reset). Same output
format as the snapshot tool (gru_learn scenario JSON like `ops/silverbolt/t034/dean_clusters_6x4_tight_sp0.65_v7.json`, plus a
`.meta.json` with source run, stage folder, episode, sim/wall time, video time): robot start = odom pose at t0, goal = that
episode's goal (start_goal.csv); every ped: position at t0 (take them 1 s back along their path, as `il_snapshot` does, so they
spawn already walking), remaining waypoints from that stage's original scenario JSON (find it from params.yaml / data.csv
`stage`), `waypoint_mode` 0 (1 is RANDOM); static obstacles from the original scenario. If `il_snapshot` exists in this
container, reuse its JSON-writing code. Names: `canon_summer_2500_trapped.json`, `canon_summer_2658_dense.json`,
`canon_summer_2858_boxed_in.json`, `canon_summer_3533_dead_end.json`.

## Check they reproduce
Suite `t035_canon_summer.yaml`: the 4 scenarios, map gru_learn, timeout 30 s, **5 episodes each**, DynamicGap, setup exactly as
T032 (static-map global planner md5 1a4b11d6…, force factor 0, VMAX 0.25, projop off, shadow labels, watchdog, record_view
`second`). Note: the summer run had dynamic agents in the global planner; say so in the report. Per scenario: result (GOAL /
TIMEOUT), time, min ped distance, time with ≥ 3 peds within 1.5 m, net progress toward goal over the 30 s, and whether the
behaviour reappears (trapped / dense / boxed in / dead end). One still per scenario at t = 2 s and t = 15 s ->
`ops/silverbolt/t035/stills/`, the full labelled video, and 30 s clips of one episode per scenario -> `ops/silverbolt/t035/clips/`.
Upload scenarios, meta, stills, clips, video and results to `gtonedrive:canonical_summer_video/`. Report short with a table.
