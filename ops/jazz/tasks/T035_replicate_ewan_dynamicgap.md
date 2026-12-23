# T035: replicate Ewan's summer DynamicGap result (50ped_daniel + airport_lanes, vmax 0.25)

Context (Aditya, from Abdel): Ewan's June slides (Reactive_pedestrian_MGS_vs_DG_Statistical_analysis_0vspoint3, branch
`manual_gap_selection`) had DynamicGap collide in 28-32% of episodes: 50ped_daniel (random plaza crowd) and airport_lanes
(lanes of people), 10 variants each, 5 sets x 5 episodes per variant, ped vmax 0.25, pedestrian force factor 0.0 (and 0.3:
no difference). Today DynamicGap is nearly collision-free in our envs. Abdel wants DynamicGap only (no MGS) re-run on
Ewan's environments, on jazz and on sunstreaker. Runs after T034 (pause/upload). Aditya authorised this task.

1. **Find Ewan's environments** (read only). Search the container for scenario JSONs and suites named like `50ped_daniel`,
   `daniel`, `airport`, `lanes` (worlds/*/scenarios, benchmark/suites, also `git log --all --oneline -- '*airport*' '*daniel*'`
   in simulation-setup and arena-rosnav, and the DynamicGap `manual_gap_selection` branch on github ivaROS/DynamicGap if it
   carries suites). Report: file paths, map, ped counts, variants, start/goal, whether `0_50ped_middle_start_v2..v11` are the
   50ped_daniel variants (compare md5 or content), and anything that sets a force factor in them.
   If you cannot find both, run what you found and report exactly what is missing (needs-human: ask Ewan/Abdel).
2. **Pedsim force factor then vs now.** Report `git log -p` for the `robotStrength` fallback line in pedsim_ros
   `libpedsim/src/ped_agent.cpp` (when it became `: 0.3`), and whether Ewan's "0.0" would have been replaced by 0.3 in that code
   (see ops/jazz/done/T026*). jazz now has the T029 patch (0.0 really is 0.0): keep it, note it in the report.
3. **Suite** `ewan_replicate_1222.yaml` (new file, refuse to overwrite): the 50ped_daniel and airport_lanes variants, 5 episodes
   each, Ewan's timeouts if the suites have them (else 180 s). This is round 1 (about 100 episodes); if it shows a collision rate
   near Ewan's, Aditya will scale to 25 per variant.
4. **Run DynamicGap** (check nothing runs; settings as now: VMAX 0.25 local edit, projection_operator false, dynamic_gap mgs_bc)
   the T016 way (`ops/silverbolt/done/T016*`):
   `roslaunch arena_bringup start_trials.launch tm_modules:=benchmark benchmark_suite:=ewan_replicate_1222.yaml ped_vmax:=0.25 record_il:=true il_data_root:=/root/il_data/ewan_replicate_1222 il_operator:=dynamicgap_auto`
   (`docker exec -d`, `DISPLAY=:1 xhost +local:root` first; log to `/root/il_data/ewan_replicate_1222_launch.log`). Check the
   `/ped_vmax` and `.../default_actor_config/VMAX` rosparams read 0.25 and `local_planner:=dgap man_gap:=False`.
   Watch the first ~10 min, report ETA, leave it running.
5. When it ends (if within this task, else in a later task), score with `/root/il_data/video_kept_v2/score_positions.py` or the T016
   contacts scorer: per environment and variant, episodes, collision episodes (ped centre within 0.55 m), goal reached, timeouts.

Delete nothing.
