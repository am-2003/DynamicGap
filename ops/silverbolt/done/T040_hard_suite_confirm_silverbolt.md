# T040: confirmation pass of hard_1224 (silverbolt's part), DynamicGap, 3 episodes per stage
Status: done
When: 2026-12-24 19:50–20:24 EST on silverbolt (run 19:51–20:17)

## Done
- **T048 was already in the clone**, so there was no wait. Every md5 in `ops/jazz/t048/` matched `hard_1224_scenarios.md5`, and the suite matched `a2b37aaa…`.
- **Installed with `cp -n`** (staged in `~/il_share/t040/install/`). None of the files existed before, and the installed md5s all match (`t040/md5_installed_t040.txt`).
  - From `ops/jazz/t048/`: 5 new jsons (dean_m1, startcrowd_h1, stopped_h1, boxedin_m1, pinned_m1) and `hard_1224_part_silverbolt.yaml`.
  - **Not as T048 said:** `amended_1224_5_nwstream_v11.json` was **not** installed on silverbolt (it ran only on jazz, in T046/T047). I installed it from `ops/jazz/t046/scenarios/`, where it has the same md5 `3817ea49…` as T048's list.
  - `col_samedir_v11_1` was already installed (`8696e3d3…`).
- **Setup is the same as T037.**
  - The scripts are T037's (via the unused T038 staging) with only the paths changed: `t040/t040_run.sh`, watchdog, labels_keeper.
  - Before the run: nothing was running, dynamic_gap was on `shadow_labels_local` at 79e2f2c, the launch md5 was `dc023a0e`, `VMAX = lp("VMAX", 0.25)`, and `xhost +local:root` on :1 worked.
  - Live params: `/force_factor` 0.0, `/ped_vmax` 0.25, shadow true, `learned_gap_scorer` false, projop false, global `obstacle_layer` false, `static_map` true.
  - Labels ran at 10.0 Hz. The costmap check found 0/41 peds on lethal cells.
  - The recording still `t040/recording_check.jpg` shows the labels and the purple plan.
- **Run:** `/root/il_data/t040_hard_silverbolt_rec`, 21 episodes in 26 min.
  - The watchdog logged "run ended normally", and **there was no mbf crash**. The only "has died" lines are the 2 normal rosmaster SIGTERMs from the stage relaunch.
- **Scored** with `score_t038.py`, run `silverbolt_hard_1224`.
- **RTF per episode** is Δsim/Δwall from reset to the next begin. Every episode has a measured value, including the last one, since a `begin 21` row exists. Written to `results/rtf_per_episode.csv`.
- **Clips:** `make_clips_t040.py` (T037's script with only the names changed, plus the RTF CSV) made 12 contact clips and the full labelled video (174 MB). Frame check: `t040/clip_frame_check.jpg`.
- **Uploaded** with `rclone copy` to `gtonedrive:amended_v6v11_1224/hard_1224/silverbolt/`: `suite/`, `results/`, `clips/`, `full/` and `scripts_and_checks/`. `check --size-only --one-way`: **29 matching, 0 differences**.

## Results (silverbolt part, 21 episodes)
Contact means a ped centre ≤ 0.55 m from the robot.

| # | stage | contact eps /3 | contacts | min dist m | GOAL / TIMEOUT | RTF per ep |
|---|---|---|---|---|---|---|
| 1 | dean v7 nogroups_m1 (new, mirrored) | **3/3** | 12 | 0.02 | 3 / 0 | 0.74, 0.75, 0.76 |
| 2 | amended_1224_5_nwstream_v11 | **3/3** | 3 | 0.04 | 3 / 0 | 0.58, 0.57, 0.58 |
| 3 | col_samedir_v11_1 | 2/3 | 2 | 0.40 | 2 / 1 | 0.58, 0.60, 0.60 |
| 4 | amended_1224_1_startcrowd_v6_h1 (new) | 0/3 | 0 | 0.64 | 3 / 0 | 0.57, 0.57, 0.56 |
| 5 | col_stopped_v11_1_h1 (new) | 0/3 | 0 | 0.63 | 0 / 3 | 0.57, 0.57, 0.57 |
| 6 | amended_1224_10_boxedin_bc4v3bc8_m1 (new, mirrored) | 2/3 | 6 | 0.46 | 2 / 1 | 0.55, 0.56, 0.56 |
| 7 | amended_1224_9_pinned_v4bc7_m1 (new, mirrored) | 2/3 | 4 | 0.36 | 3 / 0 | 0.57, 0.56, 0.56 |
| | **total** | **12/21 = 57%** | **27** | | 16 / 5 | 0.55–0.76 |

- **This part's contact-episode rate is 12/21 = 57%.** Without Dean's stage it is 9/18 = 50%. T048 estimated about 62% for the suite.
- **Combined rate for the whole hard_1224 suite: 21/42 = 50%,** from silverbolt 12/21 and jazz 9/21 (T049). There were 43 contacts in all.
  - Without the two Dean stages it is 15/36 = 42%.
- **The mirrored `_m1` stages held up:** dean 3/3, boxedin 2/3, pinned 2/3. On jazz the originals gave 3/3, 3/3 and 0/3.
- **All three `_h1` stages across both PCs gave 0/3:** startcrowd and stopped here, midcross and singlecross on jazz.
  - `stopped_h1` timed out in all 3 episodes, with the robot 6.9–7.0 m from the goal. This is the same pattern as jazz's `singlecross_h1`: a 15 s timeout ends the episode before the crossing.
- **RTF:**
  - 0.74–0.76 for Dean's stage (41 peds)
  - 0.55–0.60 for the 50-ped stages
  - 0.59 overall (911 s sim / 1545 s wall, first reset to last begin)
- **Files:**
  - In ops: `ops/silverbolt/t040/` (`results/summary_t040.md`, `episodes/contacts/rtf` CSVs, `clips/clips.csv`, scripts, checks).
  - In the container: `/root/il_data/t040_hard_silverbolt_rec/` (958 MB).

## Problems / needs
- No blockers, and nothing needs a human.
- **T048's "kept jsons installed on both PCs" was wrong for nwstream.** It is now installed here from `ops/jazz/t046`, with a matching md5.
- **The scorer shortens one stage name.** `score_t038.py` shortens a stage name ending in `_v<N>`, so the nwstream stage appears as `v11` in the CSVs and its clip names (`t040_silverbolt_hard_v11_ep0*`). The scenario column and the clip banners give the full name.
- **Suggestion (as jazz said):** the `_h1` hardening did not raise the rate on either PC (0/12). The 15 s col_* `_h1` stages likely need 25–30 s timeouts.
- **Left behind** (new files only; nothing existing was changed):
  - `~/il_share/t040/` (staging, scripts and `out/`, which is root-owned).
  - `~/t040_upload/` (180 MB, duplicates OneDrive).
  - The unused T038 script staging in `~/il_share/t038/`.
- Nothing from this task is still running; I stopped my Xvfb :95. `Pedsim.VMAX` is still 0.25.
