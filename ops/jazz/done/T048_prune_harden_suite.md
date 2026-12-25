# T048: prune the 25-stage suite to the hard stages (no sim)
Status: done
When: 2026-12-24 19:31–19:45 EST on jazz

## Done
- **Waiting:** silverbolt's T037 report was already on `ops` at the start, so there was no wait.
- **Pooled evidence** (`t048/pool_t048.py` → `pooled_t048.csv`, `pooled_episodes_t048.csv`):
  - Covers every run of the 25 scenario files from T047, T037, T046, T045, T036, T035, T043/T044 and T032: 196 episodes in all, 65 with a contact (33%).
  - The files are the same md5 in every run (checked in T037/T047).
  - CUT_OFF episodes from mbf crashes are excluded.
  - T043 attempt 1 (in `_discarded`) only ran two v5 stages that are not in the suite, so it adds nothing.
  - **RTF** is Δsim/Δwall between consecutive resets, from the raw `episodes.csv` files: jazz from the container, and silverbolt T032/T035/T036 from OneDrive (copies in `t048/raw/`). T037's raw files were not uploaded, so for T037 I used the RTFs from its report: 0.60 for 50 peds, 0.95 for 35 peds, 0.76 for Dean.
- **Contact positions:** `t048/contact_pos_t048.py` read the jazz session bags in the container and wrote `contact_pos.csv` (robot and ped position and velocity at each contact).
- **New scenarios:** built by `t048/make_hard_t048.py` in the container (new files only, in `/root/share/t048/out`), with preview `t048/previews_t048.png`.
  - Earlier builds that had overlapping clone spawns, and one built from a stale script, are in `~/aditya_il_share/t048/_discarded/`.
- **Suites:** written by `t048/make_suite_t048.py`. They are not installed in the container; no sim was run.
- **Uploaded** with `rclone copy` to `gtonedrive:amended_v6v11_1224/hard_1224/`: suites, parts, md5 list, new jsons, CSVs, scripts and preview. `check`: 28 matching, 0 differences.

## Results
**Pooled per-stage evidence:**

| stage | eps | contact eps | rate | min m | TO | RTF | decision |
|---|---|---|---|---|---|---|---|
| col_headon_v6_1 | 6 | 6 | 100% | 0.46 | 0 | 0.59 | keep |
| dean v7 nogroups | 13 | 13 | 100% | 0.01 | 2 | 0.75 | keep + `_m1` |
| amended 10 boxedin | 8 | 6 | 75% | 0.29 | 2 | 0.56 | keep + `_m1` |
| amended 9 pinned | 8 | 5 | 62% | 0.36 | 1 | 0.56 | keep + `_m1` |
| amended 5 nwstream | 8 | 4 | 50% | 0.14 | 0 | 0.56 | keep |
| amended 8 crossstream | 8 | 4 | 50% | 0.38 | 0 | 0.57 | keep |
| col_samedir_v11_1 | 6 | 3 | 50% | 0.40 | 2 | 0.59 | keep |
| amended 1 startcrowd | 8 | 3 | 38% | 0.49 | 0 | 0.57 | → `_h1` |
| amended 2 midcross | 8 | 3 | 38% | 0.54 | 0 | 0.57 | → `_h1` |
| col_stopped_v11_1 | 6 | 2 | 33% | 0.48 | 4 | 0.59 | → `_h1` |
| col_singlecross_v6_2 | 6 | 2 | 33% | 0.45 | 1 | 0.59 | → `_h1` |
| v1_050p_mixed_0_lite_fg3 (35 peds) | 11 | 3 | 27% | 0.51 | 0 | 0.92 | removed |
| amended 6 cornerstop | 8 | 2 | 25% | 0.45 | 0 | 0.57 | removed |
| v5b route_scatter_1 | 8 | 2 | 25% | 0.51 | 0 | 0.94 | removed |
| v11_50ped_bottom_left_fg3 | 8 | 2 | 25% | 0.42 | 0 | 0.58 | removed |
| col_singlecross_bc5_1 | 6 | 1 | 17% | 0.51 | 2 | 0.93 | removed |
| col_crowdcross_v11_2 | 6 | 1 | 17% | 0.49 | 2 | 0.59 | removed |
| amended 3 latecross | 8 | 1 | 12% | 0.51 | 0 | 0.57 | removed |
| v5a mixed_edge_1 | 8 | 1 | 12% | 0.53 | 0 | 0.95 | removed |
| v5b route_scatter_0 | 8 | 1 | 12% | 0.54 | 1 | 0.95 | removed |
| amended 4 turncross | 8 | 0 | 0% | 0.55 | 0 | 0.57 | removed (0 in ≥ 5) |
| amended 7 swcross | 8 | 0 | 0% | 0.60 | 0 | 0.57 | removed (0 in ≥ 5) |
| summer 2500 / 2658 / 3533 | 8 each | 0 | 0% | 0.58–0.63 | 7 / 5 / 8 | 0.59 | removed (0 in ≥ 5) |

The per-run split is in `pooled_t048.csv` and in the yaml header.

**Removed:** 14 stages below 40%, listed above. The 4 stages at 33–38% were also taken out, and each was replaced by its hardened `_h1` variant.

**Hardened (`_h1`, once):** used for amended 1 and 2, `col_stopped_v11_1` and `col_singlecross_v6_2`.
- **Method:** each ped that made a recorded contact gets 3 clones on its own path: 0.9 m ahead, 0.9 m behind and 1.8 m behind, with waypoints shifted the same way.
  - At about 0.3 m/s that puts a ped on the contact line roughly 3 s before the original and 3 s and 6 s after it.
  - The same number of peds farthest from the route are removed, so each stage keeps its ped count.
- **Clones per stage:** 9 for amended 1 (agents 49, 38, 14), 6 for amended 2 (38, 9), 6 for stopped (26, 11) and 3 for singlecross (16).
- **Checks, all pass:**
  - fg3: every ped spawn and waypoint is at least 3.05 m from the goal.
  - The robot is at least 1.05 m from every spawn.
  - Wall clearance is at least 0.65 m.
  - Clone spawns are at least 0.6 m from any other spawn. The 0.6 m case is a clone of agent38 next to agent14, whose paths cross; the source file itself has a 0.13 m pair.
  - The two drafts (stopped, singlecross) were not fg3 before. Their 6 non-key points within 3 m of the goal were pushed out to 3.05 m. Contacting peds and clones were not touched.

**Added (step 4, `_m1`):** 7 kept + 4 `_h1` = 11 stages, one short of 12, so I added mirrored variants of the ≥ 60% stages.
- Dean v7 nogroups, amended 10 and amended 9 are mirrored left to right (x' = 31.25 − x, the centre line of gru_learn's free space; robot yaw π − yaw). They needed no pushes, and wall clearance is at least 0.6 m.
- `col_headon_v6_1` is **not** mirrored: its head-on ped (agent5) spawns 1.5 m from the goal, so making it fg3 would remove the situation.

**hard_1224: 14 stages, 42 episodes.**
- Suite md5s:
  - `hard_1224.yaml` `7af25c03f6d7703a4ba4ed50f5f41eea`
  - `hard_1224_part_jazz.yaml` `ba5998160ba36729e6d0395cbfc05f57`: 7 stages, about 949 s of sim time
  - `hard_1224_part_silverbolt.yaml` `a2b37aaabbb31c9a0f6a3f0b16eaa037`: 7 stages, about 948 s of sim time. Each part has one of the two Dean stages.
- Scenario md5s are in `t048/hard_1224_scenarios.md5`. The kept ones equal T047's; the new ones are:
  - startcrowd_h1 `8b683d08…`
  - midcross_h1 `771cba8c…`
  - stopped_h1 `e3f1e346…`
  - singlecross_h1 `5a06f30a…`
  - dean_m1 `03cc8b40…`
  - boxedin_m1 `10c80d75…`
  - pinned_m1 `c6a58f99…`

**Expected suite contact rate: about 62%** (mean of the stage estimates; new variants are counted at their source's rate).
- Without Dean's two stages: 56%.
- The 7 kept, already-measured stages alone: 70% (41/57 pooled episodes).
- The `_h1` estimates are a floor in intent but untested. The `_m1` estimates assume the mirror behaves like the original.

## Problems / needs
- **No sim was run.** The 7 new jsons and the 3 suites are **not installed** on either PC.
  - The next run must `cp -n` them into `gru_learn/scenarios/` and `suites/`.
  - The 7 kept jsons are already installed on both PCs (T037/T047).
- **Silverbolt T038 report:** it shows "failed" (the agent exited with code 143). That does not affect this task.
- **Staging left behind:** `~/aditya_il_share/t048/`. It holds the build output (root-owned), `_discarded/` with 3 superseded builds, and copies of the inputs.
