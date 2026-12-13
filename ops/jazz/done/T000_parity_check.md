# T000: parity check of this PC (read-only)
Status: done
When: 2026-12-13 16:02 EST on jazz

## Done
- Copied `ops/parity_check.sh` to `~/aditya_il_share/parity_check.sh` (no earlier copy there).
- Ran it in `il_aditya` (exit 0), output in `ops/jazz/parity.txt`.
- Appended the `## host` section. `nvidia-smi -L` fails on this PC (see Problems), so its error text
  and "no GPU" are recorded there.
- Saved 12 diffs to `ops/jazz/diffs/`. The 13th modified file, `task_generator_11311.yaml`, is
  generated and was skipped as instructed.
- Nothing else on the machine was changed.

## Results
- **Repos:** 16.
- **ped_vmax:** `VMAX = lp("VMAX", 0.25)`, the expected local edit (committed value 0.5).
- **projection_operator:** `true` (`configs/mbf/local/dgap_local_planner_params.yaml`, line 12; file has no local edits).
- **Modified files, arena-rosnav** (`imitation_learning` b9a337ace7):
  - `task_generator/task_generator/constants.py`: only the VMAX line
  - `utils/plugins/rviz_plugins/src/continuous_gap_selection_tool.cpp` and `.h`
  - `arena_bringup/configs/task_generator_11311.yaml` (generated, not saved)
- **Modified files, dynamic_gap** (`dagger` 3cdf8f189c):
  - 7 files added to the index but not committed: `docker/collect_with_snapshots.sh`,
    `docker/patch_rviz_p_key.py`, `il_tools/il_crowd_moments`, `il_tools/il_snapshot`,
    `il_tools/il_snapshot_lib.py`, `il_tools/il_snapshot_suite`, `il_tools/test/test_il_snapshot.py`
  - `il_tools/eval_plans/hg_iwr_generalization.yaml`: last stage changed from
    `il_eval_sg10_35ped_shelves` to `il_eval_sg7_35ped_shelves`
  - `rviz/arena.rviz`: adds a "Snapshot" InteractiveMarkers display, disabled by default
- **Scenarios and models:** all 14 scenarios and both models are present.
- **Image:** `ghcr.io/ivaros/il-arena:latest` 17336d383f83, runtime `runc`.

### Compared with `ops/silverbolt/parity.txt` (its T003 run)
- **Identical:** all 16 repo branches and commits, the `constants.py` diff, dgap parameters,
  `start_trials.launch`, robot yamls, eval suite, scenarios, models, python/ROS/torch, image and runtime.
- **Only on jazz:** the 2 rviz plugin edits and all 9 dynamic_gap changes above. Silverbolt's
  dynamic_gap has no tracked changes.
- The script does not list untracked files, so any of those on either PC would not show up.
- This compares jazz with silverbolt only. The training setup was not available to compare here.

## Problems / needs
- **The eval plan differs between the PCs.** `hg_iwr_generalization.yaml` runs sg7 as its last stage
  on jazz and sg10 on silverbolt. Splitting that plan across both PCs would give mismatched stages.
  Someone should decide which is right before it is used.
- **NVIDIA driver mismatch on jazz.** `nvidia-smi` says "Failed to initialize NVML: Driver/library
  version mismatch": loaded kernel module 580.178.04, user library 580.196. This usually means the
  driver was updated without a reboot, which a person would need to do. "no GPU" in `parity.txt`
  means the query failed, not that there is no card. The container uses `runc` and CPU-only torch, so
  headless runs are probably unaffected; RViz/OpenGL on the desktop may be. Neither was tested.
- **Clock zones:** the container is on CST and the host on EST, so container timestamps read one hour
  earlier. UTC agrees.
- **`smartgap_scenario1.json` has two versions:** `gru_learn` (fcacbc899c) differs from the four
  `map_empty*` copies (ba1e29401b). Silverbolt has the same two versions.
- No `roslaunch` or `il_eval` process was running in the container at the time of the check.
