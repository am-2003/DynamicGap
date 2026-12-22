# T020: bring silverbolt to jazz's settings for the MGS 1222 models (git, build, non-compliant peds)
Status: done
When: 2026-12-22 14:32 EST on silverbolt

## Done
1. **Nothing running.** `run_campaign.sh il_aditya status` showed "nothing running" (the last campaign finished 2026-12-14), and `pgrep -af "roslaunch|il_eval"` in il_aditya found nothing. No sim started.
2. **DynamicGap set to mgs_bc.**
   - Before: branch `dagger`, commit `3cdf8f1` (il_eval_campaign: top up chunks until min_valid...). `git status --short` showed 3 untracked files and nothing modified:
     `il_tools/eval_plans/hg_iwr_generalization_vmax025.yaml`, `hg_iwr_generalization_vmax025_projoff.yaml`, `hg_iwr_sg11_vmax025_projoff.yaml`.
   - `git stash push -u -m "pre-mgs_bc 2026-12-22"` gave `stash@{0}: On dagger: pre-mgs_bc 2026-12-22`. It holds only those 3 eval-plan yamls (62 lines). Get them back with `git stash pop` or `git checkout stash@{0}^3 -- il_tools/eval_plans/`.
   - fetch am-2003 mgs_bc, then `git checkout -B mgs_bc FETCH_HEAD`: now at **c2e7ace** "il_train --save_every; il_pick_ckpt: pick checkpoints by closed-loop performance", as expected. Working tree clean.
   - ivaROS `imitation_learning` head is `de41142` ("Merge pull request #26 from am-2003/dagger", 2026-12-22). `git merge-base --is-ancestor de41142 HEAD` says **yes**.
   - `catkin build dynamic_gap`: all 12 packages succeeded, no warnings.
   - `devel/.private/dynamic_gap/lib/libdynamic_gap.so` has mtime 13:30:55 (container clock). The newest files in src/include (Planner.cpp, AgentVisualizer.cpp/.h) are 13:30:23. `find src include -newer lib` finds **0 files**.
3. **Non-compliant peds (jazz T029 method).**
   - pedsim_ros: branch `global_path_custom_ped`, commit **8459005**, clean before the patch. Same as jazz.
   - `ped_agent.cpp` md5 was `5e4a81bf5e6e094af3897ffdfbb7d736`, the same as jazz's original. I backed it up with `cp -p ped_agent.cpp ped_agent.cpp.bak_t020`. Then I applied `ops/jazz/t029/t029_abdel_noncompliant.patch` with `patch ped_agent.cpp < patch` after a clean `--dry-run`.
   - After the patch, md5 is **`248032250af5ebd4c1bebdd48984a58a`**, as expected. Line 557 is now `(forceFactorRobot > 0.0) ? forceFactorRobot : 0.0;`. pedsim_ros `git status` shows only `M ped_agent.cpp` and `?? ped_agent.cpp.bak_t020`.
   - `catkin build pedsim_ros`: all 10 packages succeeded. `ped_agent.cpp.o` and `libpedsim.so` were rebuilt at 13:31:27, after the patch at 13:31:20. The pedsim_simulator binary links `devel/lib/libpedsim.so`.
   - `agent.cpp` md5 is **`ad7ea8fc92baa88d73094a4d862e4ca8`** (unchanged original). It is at `pedsim_engine/pedsim_simulator/src/element/agent.cpp`, not the `pedsim_simulator/src/...` path given in the task. No other `agent.cpp` exists in the repo.
4. **Other settings** (all as required):
   - `arena-rosnav/task_generator/task_generator/constants.py:214`: `    VMAX = lp("VMAX", 0.25)`. This is the only VMAX line.
   - `simulation-setup/configs/mbf/local/dgap_local_planner_params.yaml:12`: `  projection_operator: false`
   - `arena-rosnav/arena_bringup/configs/benchmark/suites/il_eval_heldout_v2.yaml` is present (md5 c501bf74e1). It has 11 stages, 1 episode each, rto, gru_learn, timeout 120:
     il_eval_v3_50ped_bottom_left, v5_50ped_bottom_right, v7_50ped_bottom_right, v9_50ped_bottom_right, v10_50ped_bottom_right,
     v11_50ped_bottom_left, il_eval_sg11_50ped, sg4_35ped_shelves, sg5_35ped_shelves, sg7_35ped_shelves, sg10_35ped_shelves.
   - All 11 scenarios exist in `simulation-setup/worlds/gru_learn/scenarios/`, with these md5 prefixes:
     v3 72ca94e0, v5 0d07dc84, v7 d96a9791, v9 9ea177a5, v10 f074922b, v11 e296df92, sg11 fdd79328, sg4 8a38e33c, sg5 49f3da5f, sg7 fbfe7621, sg10 c7ac5c49.
5. **Fingerprint.** Ran `docker exec -i il_aditya bash -s < ops/parity_check.sh > ops/silverbolt/parity_mgs1222.txt`. It exited 0, wrote 106 lines and nothing to stderr (`parity_mgs1222.stderr` is empty). After `git pull`, **`ops/jazz/parity_mgs1222.txt` is not in the clone yet**, so I could not do the requested diff.

## Results
- dynamic_gap: `mgs_bc` c2e7ace668, built. ivaROS imitation_learning de41142 is an ancestor.
- pedsim_ros: 8459005f38. `ped_agent.cpp` is patched (md5 2480322...), and the parity diff-hash of that change is `7aff305abb`. agent.cpp is the original.
- VMAX 0.25 (constants.py diff-hash `aeef371391`). projection_operator false (yaml md5 `bc08c24cb7`, diff-hash `f57aebc964`).
- Fingerprint: `ops/silverbolt/parity_mgs1222.txt`. Python 3.8.10, ROS noetic, torch 1.12.1+cpu.
- For reference only, I compared it with jazz's **old** `ops/jazz/parity.txt` from 2026-12-13, which predates T029 and mgs_bc. Besides host and date, the differences are all expected: jazz was then on dynamic_gap dagger 3cdf8f1 with local edits, had projection_operator true, and had no ped_agent.cpp patch. One difference may not be: jazz then also had uncommitted edits in arena-rosnav `arena_bringup/configs/task_generator_11311.yaml` and `utils/plugins/rviz_plugins/src/continuous_gap_selection_tool.{cpp,h}`, which silverbolt does not have. Check whether these still exist on jazz when its parity_mgs1222.txt arrives.

## Problems / needs
- The diff against jazz is still to do. Once jazz pushes `ops/jazz/parity_mgs1222.txt`, run `diff ops/jazz/parity_mgs1222.txt ops/silverbolt/parity_mgs1222.txt`. Lines that should match: dynamic_gap mgs_bc c2e7ace668, pedsim_ros ped_agent.cpp diff=7aff305abb, constants.py diff=aeef371391, dgap yaml diff=f57aebc964 / md5 bc08c24cb7, and il_eval_heldout_v2.yaml md5 c501bf74e1.
- The task's agent.cpp path was wrong (see step 3). The file was found and verified at `pedsim_engine/pedsim_simulator/src/element/agent.cpp`.
- The parity script's scenario section lists only 6 of the 11 heldout_v2 scenarios (v3, v7, v10, sg5, sg7, sg11) plus others. I checked all 11 directly in step 4.
- simulation-setup has an untracked `configs/mbf/local/dgap_local_planner_params.yaml.orig`. It is a leftover, not loaded, and I left it alone.
- I deleted nothing and started no sim. The 3 dagger eval-plan yamls are kept in stash@{0}.
