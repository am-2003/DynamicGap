# T004: compare this PC with the training setup (read-only)
Status: done
When: 2026-12-13 on silverbolt

## Done

- Read all four reference diff files and versions.yaml from `ops/reference/training_sunstreaker_2026-11-28/`.
- Checked `ba06050a` in `/root/arena_ws/src/arena/arena-rosnav`: not present, fetched from origin (read-only).
- `git log --oneline ba06050a..HEAD`: 4 commits, all deletions of suite helper files
  (`il_dataset_small_v1_part{1,2,3,4}.yaml`).
- `git diff --stat ba06050a HEAD`: 4 suite files deleted, 173 lines total — all skipped per task rules.
- Filtered diff (task_generator/, arena_bringup/launch/, utils/plugins/, *.py/*.cpp/*.h/*.launch/*.yaml
  excluding suites and task_generator_*.yaml): **empty**. Saved to
  `ops/silverbolt/diffs/training_vs_here_arena-rosnav.diff`.
- Checked every non-suite, non-skip file from each reference diff against the container.

## Results

### Step 1 — arena-rosnav commit

| Metric | Value |
|---|---|
| Training commit | ba06050a85f0d74d4d121857b9952a8bf34b3620 (imitation_learning) |
| Silverbolt HEAD | b9a337ace (same branch) |
| Commits ahead of training | 4 (all suite-file deletions, not runtime-relevant) |
| Runtime diff (filtered) | empty |

### Step 2 & 3 — file-by-file table

Files from reference diffs, skipping suites/*.yaml, resume_*.lock, task_generator_*.yaml, *.bkup, rviz files, and config.yaml entries that only pick a suite.

| File (repo-relative) | Source diff | Training change present here? | What differs |
|---|---|---|---|
| `task_generator/task_generator/constants.py` | arena-rosnav.diff | **yes** | `Pedsim.VMAX = lp("VMAX", 0.25)` matches training. Silverbolt has this as a dirty working-tree change (identical to training). |
| `arena_bringup/configs/task_generator_11311.yaml` | arena-rosnav.diff | **no** | Training changed port-11311 file: seed → 1560450211, added `timeout: 120`. Silverbolt's port-11311 file is clean from the commit: seed=843009320, no timeout. Silverbolt's dirty file is `task_generator_11312.yaml` (different port), not 11311. |
| `configs/mbf/local/dgap_local_planner_params.yaml` | simulation-setup.diff | **no** | Training had `projection_operator: false` as an uncommitted edit. Silverbolt's simulation-setup working tree is **clean**; the committed value is `projection_operator: true`. |
| `arena_bringup/configs/benchmark/config.yaml` | arena-rosnav.diff + arena_bringup.diff | skipped | Only picks a suite. |
| All `suites/*.yaml` entries | arena-rosnav.diff + arena_bringup.diff | skipped | Suite files, not runtime code. |
| `configs/benchmark/resume_11311.lock` | arena_bringup.diff | skipped | Resume lock. |
| `rviz/arena.rviz` | dynamic_gap.diff | skipped | RViz layout only. |

### Runtime-relevant differences between training and silverbolt

| Component | Training (sunstreaker 2026-11-28) | Silverbolt (now) | Could change robot/ped behaviour? |
|---|---|---|---|
| `simulation-setup/configs/mbf/local/dgap_local_planner_params.yaml` → `projection_operator` | `false` (dirty edit on top of fc62229a) | `true` (committed value; working tree clean) | **Yes — robot behaviour**. The projection operator modifies DynamicGap velocity commands to enforce gap constraints. Training collected data with it disabled; eval here runs with it enabled. This directly alters the robot's output velocities. |
| `arena_bringup/configs/task_generator_11311.yaml` → `seed` | 1560450211 (dirty) | 843009320 (committed, clean) | **Minor/yes**. Different seed → different random pedestrian spawns when using the RANDOM task manager on port 11311. For SCENARIO mode (used by IL suite), seed is ignored. |
| `arena_bringup/configs/task_generator_11311.yaml` → `timeout` | `timeout: 120` present (dirty) | absent | **Minor**. Affects episode time limit when using this YAML; the IL suite stages set their own timeouts per-stage so this only matters for free-running RANDOM mode on port 11311. |
| `task_generator/task_generator/constants.py` → `Pedsim.VMAX` | 0.25 (dirty) | 0.25 (dirty, identical edit) | **No difference**. Both machines have the same local edit; pedestrian speed is 0.25 m/s. |
| `arena-rosnav` branch / HEAD | ba06050a (imitation_learning) | b9a337ace (imitation_learning, 4 suite commits ahead) | No. All 4 extra commits only delete suite helper files. |
| `dynamic_gap` branch / HEAD | 02c4ef52 (imitation_learning) | 3cdf8f1 (dagger, ~20 commits ahead) | **Yes — robot behaviour**. Training used the imitation_learning branch; silverbolt is on the dagger branch with eval-campaign, HG-DAgger, and scoring changes added after that date. Code paths differ substantially. |
| `simulation-setup` HEAD | fc62229a | fc62229a | Same. |
| `arena-rosnav` arena_bringup sub-repo structure | Separate repo (b0498853) with dirty suite/config edits | Inside arena-rosnav, HEAD = ba06050a | Only suites and config picks were different; no runtime code change. |

## Problems / needs

- **`projection_operator` mismatch is the most critical runtime difference.** Training collected expert demonstrations with `projection_operator: false`; silverbolt currently has `true`. Any evaluation or further collection on this PC will produce different robot motion than training. A human should decide whether to set it to `false` to match training, or whether this is intentional.
- **`dynamic_gap` branch divergence**: silverbolt is 20+ commits ahead of the training snapshot on a different branch (`dagger`). Most commits are eval tooling but some touch data-pipeline and planner code (e.g., `pedOdomCB` crash fix, scoring changes). Whether this affects collection fidelity depends on which code paths run during the IL data collection.
- `task_generator_11311.yaml` seed/timeout mismatch is low-risk for SCENARIO-mode collection (seed ignored) but worth noting.
