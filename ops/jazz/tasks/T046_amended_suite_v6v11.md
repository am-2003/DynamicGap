# T046 (jazz): build the amended 10-stage suite (v6/v11-like collisions, scattered, goal kept clear) and test it (after T045)

Aditya: "start creating the suites with the previous conditions, i.e. goal extended from pedestrians, more scattered than
before, similar to v6 / v11, build off collision scenarios from other versions too." Short report only (he doesn't need a
long write-up). No deletions (move to `/root/il_data/to_be_deleted/`), no changes to code repos except generating scenario/suite
files; scripts in `ops/jazz/t046/`. One sim at a time: wait for T045's run to finish.

## Conditions (same as the earlier best_case suites)
- gru_learn, open map (no shelves/static obstacles), 50 peds per stage unless a source has fewer, `waypoint_mode` as the source
  generator uses, VMAX 0.25.
- **Goal kept clear of pedestrians, "fg3":** goal moved/extended along the robot's route so no ped spawns or waypoints within 3 m
  of it (same rule that made the `*_fg3.json` files in `best_case_MGS_scenarios_1221_v5`; `il_crowd_scenarios --goal-free 3`
  for generated ones). Route length 12–16 m.
- **More scattered than before:** pedestrians spread over the whole route area rather than one block; for v6/v11-based stages,
  jitter each ped's spawn and waypoints (seeded) so the crowd is less clumped but the same density along the robot's route;
  use `il_crowd_scenarios --layouts scatter / route_scatter` style for generated ones. Robot ≥ 1 m from every ped at spawn.

## The 10 stages
1. **4 v6-like and 3 v11-like stages:** variants of `0_50ped_middle_start_v6.json` / `_v11.json` built to recreate their collision
   situations, using your T045 types for v6 and v11 (where and how the contacts happened: e.g. v11's north-west crossing stream,
   v6's contacts near the start and around the middle crossing). Keep the robot start inside/near the crowd as in the originals.
2. **3 stages from other envs' collision types:** the T045 types seen in v3, v4 and best_case stages 4/7/8 (pinned in a cluster,
   dithering/boxed in, crossing stream). Grow your best reproducing T045 drafts of those types into full stages (fg3 goal, 12–16 m,
   scattered peds filling the rest of the route).
Name them `amended_1224_<n>_<type>_<source>.json`; suite `amended_v6v11_1224.yaml` (5 episodes each, timeout 120 s, header comment
saying what each stage is and where it came from). Copy all files to `ops/jazz/t046/` too.

## Test and adjust once
Run DynamicGap on the suite, setup exactly as T044 (static-map global planner, ff 0, VMAX 0.25, projop off, shadow labels,
recorded, T044 watchdog). Abdel's target is about **30% of episodes with contact** overall. Score with `score_t038.py`.
If a stage has 0/5 contact episodes and min ped distance > 0.7 m, replace it once with a harder variant (more peds on the route
or a different seed) and rerun only that stage. Contact clips (T043 overlay, stage name in banner). Upload suite, scenarios,
results, clips, full video to `gtonedrive:amended_v6v11_1224/`.
Report (short): stage table (name, source/type, peds, route m, contact eps /5, min distance, goals), overall contact rate,
anything replaced.
