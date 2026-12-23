# T001: replicate Ewan's summer DynamicGap result on sunstreaker (50ped_daniel + airport_lanes, vmax 0.25)

Context (Aditya, from Abdel): Ewan's June slides (branch `manual_gap_selection`) had DynamicGap collide in 28-32% of episodes
on 50ped_daniel (random plaza crowd) and airport_lanes (lanes of people), 10 variants each, 5 sets x 5 episodes per variant,
ped vmax 0.25, pedestrian force factor 0.0. Today DynamicGap is nearly collision-free in our environments. Abdel wants
DynamicGap only re-run on Ewan's environments on sunstreaker and on jazz (jazz T035). This is the first task on this PC:
read the sunstreaker section of AGENT.md. Aditya authorised this task. Change no code or config.

1. **Fingerprint** (read only): `bash ops/parity_check.sh ~/MGS_arena_has_issues/arena_ws/src ~/il_data/models > ops/sunstreaker/parity.txt`
   (if ~/il_data/models is missing, pass any path). Report each repo's branch/commit and uncommitted changes, the `VMAX = lp(...)`
   line in task_generator constants.py, `projection_operator` in simulation-setup `configs/mbf/local/dgap_local_planner_params.yaml`,
   and the `robotStrength` fallback line (~556-557) in pedsim_ros `libpedsim/src/ped_agent.cpp` (0.3 or 0.0?). Compare with
   `ops/reference/training_sunstreaker_2026-11-28/versions.yaml` and say what changed since then.
2. **Find Ewan's environments**: scenario JSONs and suites named like `50ped_daniel`, `daniel`, `airport`, `lanes`
   (worlds/*/scenarios, benchmark/suites, `git log --all` in simulation-setup/arena-rosnav, the dynamic_gap `manual_gap_selection`
   branch). Report paths, map, ped counts, variants, and whether `0_50ped_middle_start_v2..v11` are the 50ped_daniel variants.
   If you can't find both, run what you found and report what is missing (needs-human).
3. **Suite** `ewan_replicate_1222.yaml` (new file in the suites folder; refuse to overwrite; this is the one file you may add):
   the 50ped_daniel and airport_lanes variants, 5 episodes each, Ewan's timeouts if present (else 180 s).
4. **Run DynamicGap** (check nothing runs; display set):
   `roslaunch arena_bringup start_trials.launch tm_modules:=benchmark benchmark_suite:=ewan_replicate_1222.yaml ped_vmax:=0.25 record_il:=true il_data_root:=$HOME/il_data/ewan_replicate_1222 il_operator:=dynamicgap_auto`
   with `setsid nohup ... > ~/il_data/ewan_replicate_1222_launch.log 2>&1 &`. If `record_il` is not a launch arg in this workspace,
   run without it and say so. Check `/ped_vmax` reads 0.25 and the planner is DynamicGap (not manual). Watch ~10 min, report ETA,
   leave it running. Same suite, settings and episode count as jazz T035 so the two can be compared.

Delete nothing.
