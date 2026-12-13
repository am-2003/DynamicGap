# T002: bring the training sessions' recorded versions into the ops repo
Status: done
When: 2026-12-13 16:23 EST on jazz

**Main finding: the training data mixes two setups.** The 6 base sessions (Nov 11) point to
`projection_operator: true` and ped VMAX 0.5. All 14 HG rounds (Dec 2-4) used `false` and 0.25.

## Done
- Downloaded `training_versions.tgz` (60,670 bytes) to `/tmp/trainref/` on the first try.
- Unpacked it into `ops/jazz/reference_training/`: 52 files, 20 sessions.
- The archive has no `versions/*.diff` for the HG rounds. I read those diffs (read-only) from jazz's own
  copies in `/root/il_data/hg_dagger_ewan_r*`. The `versions.yaml` and `params.yaml` of all 14 rounds
  there are identical (md5) to the archive's.
- No repo, config or data on the machine was changed, and nothing was started.

## Results
### Same in all 20 sessions
| Repo | Branch | Commit | Dirty |
|---|---|---|---|
| arena-rosnav | imitation_learning | ba06050a85 | yes |
| arena_bringup (separate repo) | main | b049885303 | yes |
| evaluation | imitation_learning | 039890086f | no |
| simulation-setup | imitation_learning | fc62229aea | base: **no**, HG: **yes** |

dynamic_gap is clean in every session; its commit varies (below). pedsim is not listed in any `versions.yaml`.

### Per session
| Session | dynamic_gap | simulation-setup dirty | projection_operator | ped VMAX |
|---|---|---|---|---|
| dgap_26-11-11_18-15-00_il_small_cs1_reopening | faf729ae87 (imitation_learning) | no | true (inferred) | 0.5 (inferred) |
| dgap_26-11-11_18-57-01_il_small_cs5_redirecting | faf729ae87 | no | true (inferred) | 0.5 (inferred) |
| dgap_26-11-11_19-49-02_il_small_cs5_redirecting | faf729ae87 | no | true (inferred) | 0.5 (inferred) |
| dgap_26-11-11_20-48-01_il_small_cs5_redirecting | faf729ae87 | no | true (inferred) | 0.5 (inferred) |
| dgap_26-11-11_21-11-59_il_small_sg6_35ped_static | faf729ae87 | no | true (inferred) | 0.5 (inferred) |
| dgap_26-11-11_21-58-50_il_small_v6_50ped_bottom_left | faf729ae87 | no | true (inferred) | 0.5 (inferred) |
| hg_dagger_ewan_r1 / dgap_26-12-02_20-19-47 | da5d59f0f9 (dagger) | yes | **false** | **0.25** |
| hg_dagger_ewan_r2 / dgap_26-12-02_22-09-23 | da5d59f0f9 | yes | **false** | **0.25** |
| hg_dagger_ewan_r3 / dgap_26-12-02_22-24-53 | 11e0b711c2 | yes | **false** | **0.25** |
| hg_dagger_ewan_r4 / dgap_26-12-02_22-36-23 | 11e0b711c2 | yes | **false** | **0.25** |
| hg_dagger_ewan_r5 / dgap_26-12-02_22-52-43 | 11e0b711c2 | yes | **false** | **0.25** |
| hg_dagger_ewan_r6 / dgap_26-12-02_23-13-21 | 11e0b711c2 | yes | **false** | **0.25** |
| hg_dagger_ewan_r7 / dgap_26-12-02_23-26-05 | 11e0b711c2 | yes | **false** | **0.25** |
| hg_dagger_ewan_r8 / dgap_26-12-02_23-39-39 | 11e0b711c2 | yes | **false** | **0.25** |
| hg_dagger_ewan_r9 / dgap_26-12-04_01-24-06 | 14aaa2b67d | yes | **false** | **0.25** |
| hg_dagger_ewan_r10 / dgap_26-12-04_01-42-41 | 14aaa2b67d | yes | **false** | **0.25** |
| hg_dagger_ewan_r11 / dgap_26-12-04_02-00-45 | 14aaa2b67d | yes | **false** | **0.25** |
| hg_dagger_ewan_r12 / dgap_26-12-04_02-14-45 | 14aaa2b67d | yes | **false** | **0.25** |
| hg_dagger_ewan_r13 / dgap_26-12-04_02-51-49 | 4f7783ed45 | yes | **false** | **0.25** |
| hg_dagger_ewan_r14 / dgap_26-12-04_03-06-25 | 4f7783ed45 | yes | **false** | **0.25** |

All HG session names end in `_il_small_cs1_reopening`, and all HG rounds are on branch `dagger`.

### Where the two values come from
- **HG rounds: read directly** from jazz's diffs. `simulation-setup.diff` (same md5 in all 14) changes
  `projection_operator` from true to false, and `arena-rosnav.diff` sets `VMAX = lp("VMAX", 0.25)`.
- **Base sessions: inferred.** Neither value is written in their params or diffs.
  - projection_operator: simulation-setup was clean, and fc62229aea has `true` committed.
  - VMAX: their `arena-rosnav.diff` touches only `task_generator_11311.yaml`, so `constants.py` was as
    committed (0.5). ba06050a is not on jazz; the 0.5 comes from the "before" line of the Nov 28
    reference diff, which has the same base commit. `params.yaml` has no `ped_vmax`, so the launch
    argument did not override it.
  - The recorder sets `dirty` from `git status` on tracked files, so an edit to either file would show up.
    An edit made and reverted around the recording would not.

## Problems / needs
- **Decision for Aditya: which setup should the evals match?** T005 (silverbolt, safety filter off) used the
  Nov 28 reference session. That matches the HG rounds but apparently not the base sessions. `false` + 0.25 fits
  the HG rounds; a model trained only on the base sessions would have seen `true` + 0.5.
- **The PCs currently differ.** At today's parity check (T000) jazz had `projection_operator: true` and
  VMAX 0.25, which matches neither group. Silverbolt is now `false` and 0.25 (T005). Set jazz to the chosen
  values before running evals on it, and do not mix results across the two settings.
- **The archive lacks the HG diffs**, so `ops/jazz/reference_training/` does not show the HG values by itself.
  They are on jazz if wanted in the repo; I did not add them because the task did not ask for it.
