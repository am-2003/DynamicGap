# T009: run shard 2/2 of the 0.25 / filter-off campaign on jazz (stages v7 and sg5)

Approved by Aditya: move part of the silverbolt campaign to jazz, keeping the same settings.
Silverbolt keeps shard 1/2 (v3, v10, sg7). This PC runs shard 2/2: il_eval_v7_50ped_bottom_right
and il_eval_sg5_35ped_shelves, both models each (4 jobs, roughly 20 h).
The experiment must not differ from silverbolt's in anything but the machine.

1. Nothing may be running (rule 2): `docker exec il_aditya pgrep -af "roslaunch|il_eval|rviz|gzserver|flatland"`.
   If anything runs (Aditya may have a sim open), do NOT stop it: status needs-human, "close the sim on jazz".
2. Verify; stop with status failed if any differs (report every value):
   - arena-rosnav HEAD `b9a337ace`, constants.py line `VMAX = lp("VMAX", 0.25)`.
     Allowed local edits in arena-rosnav: constants.py, task_generator_*.yaml, the RViz plugin
     continuous_gap_selection_tool.{cpp,h}. Anything else modified: failed.
   - simulation-setup HEAD `fc62229ae`, the only local edit is `projection_operator: false` in
     configs/mbf/local/dgap_local_planner_params.yaml.
   - dynamic_gap HEAD `3cdf8f189`. `git diff --stat` may only touch `il_tools/`, `docker/`, `rviz/`.
     Anything under src/, include/, launch/, config/, CMakeLists.txt, package.xml modified: failed.
     Also `md5sum il_tools/il_eval_campaign il_tools/il_eval_repeat il_tools/il_eval_model` must be
     03d93a6cf9681d64f30f4d770e5b3cdc, 872cc45bf235daa0742339871a4a2fa1, 05eaf9ba1ec0ce34d568594d3f4c488e.
   - md5sum of `il_eval_heldout_v2.yaml` (find it under /root/arena_ws); report it (silverbolt reports its own in T007).
   - models: base_bc `/root/il_data/models/aditya_ewan_r0_retrain_seed2` = 36c34f14b1,
     hg_iwr_r14 `/root/il_data/models/aditya_ewan_hg_iwr_r14_seed0` = 5f37989ee5
     (`cd DIR && find . -type f ! -name '*.log' | sort | xargs md5sum | md5sum | cut -c1-10`).
3. Write the plan, exactly this content, to
   `/root/arena_ws/src/planners/dynamic_gap/il_tools/eval_plans/hg_iwr_generalization_vmax025_projoff.yaml`
   (if the file exists and differs, move the old one to /root/il_data/to_be_deleted/ first).
   Its md5sum must be `0fe8c3c7929a966c287889dcbb57bec0`:
```
# Does HG-DAgger + IWR's sg11 result hold on other held-out scenarios?
# Run with: il_eval_campaign this_file [--shard 1/2]   (paths are inside the il-arena container)
# Jobs run in stage order: the three 50-pedestrian stages (both models) finish before the shelves start.
name: hg_iwr_generalization_pedsim_vmax0.25_projop_off
from_suite: il_eval_heldout_v2.yaml
episodes: 150          # per model per stage (aborted episodes are dropped afterwards)
chunk: 30              # a planner crash loses at most the rest of one chunk
min_valid: 130         # crashes cut chunks short: add chunks until each model has this many valid episodes
max_extra_chunks: 10   # but give up after this many extra chunks (then compare with what there is)
port: 11312
out_root: /root/share/evals/pedsim_vmax0.25_projop_off   # results land on the host disk
models:                        # first model = reference for the tests
  base_bc: /root/il_data/models/aditya_ewan_r0_retrain_seed2
  hg_iwr_r14: /root/il_data/models/aditya_ewan_hg_iwr_r14_seed0
stages:
  # main: held-out open crowds, 50 pedestrians (sg11 already done)
  - il_eval_v3_50ped_bottom_left
  - il_eval_v7_50ped_bottom_right
  - il_eval_v10_50ped_bottom_right
  # then: held-out shelves, 35 pedestrians. move_base_flex crashes more here,
  # so smaller chunks: a crash reruns at most 15 episodes
  - {name: il_eval_sg5_35ped_shelves, chunk: 15}
  - {name: il_eval_sg7_35ped_shelves, chunk: 15}
```
   Dry run: `il_eval_campaign PLAN --shard 2/2 --dry-run` must list exactly 4 jobs: base_bc and
   hg_iwr_r14 on v7, then on sg5. Paste it.
4. `mkdir -p /root/share/evals/pedsim_vmax0.25_projop_off` and write `SETUP.txt` there like silverbolt's
   (date, host jazz, VMAX line, projection_operator line, the three HEADs, `git diff --stat` of each,
   plan content, model checksums, "shard 2/2").
5. `DISPLAY=:1 xhost +local:root` (find the display in /tmp/.X11-unix; needs-human if it fails).
6. Start with the launcher used for the 0.5 campaign on jazz (`~/run_campaign.sh` or the setup_eval_pc.sh
   one; find it), plan above, shard `2/2`, detached as it does. If no launcher exists, run
   `docker exec -d il_aditya bash -ic 'il_eval_campaign PLAN --shard 2/2 > /root/share/evals/hg_iwr_generalization_vmax025_projoff_2of2.out 2>&1'`.
7. Wait ~12 min. Check chunk 1 produces episodes (episodes.csv grows) and, read-only on the running sim,
   `/pedsim_agents/input` vmax 0.25 for all peds and `/rto/move_base_flex/DynamicGapPlannerROS/projection_operator` false.
   If it died: failed, paste the error lines, do not restart.
8. Report: all checks, dry-run, start time, first status lines. Note the files to watch.
