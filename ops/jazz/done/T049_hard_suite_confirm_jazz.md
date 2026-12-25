# T049: confirmation pass of hard_1224 (jazz's part), DynamicGap, 3 episodes per stage
Status: done
When: 2026-12-24 19:44–20:18 EST on jazz

## Done
- **T048 report** was already in the clone, so there was no wait.
- **Installed with `cp -n`** from `ops/jazz/t048/` (staged in `~/aditya_il_share/t049/install/`):
  - The 7 new scenario jsons went into `gru_learn/scenarios/`. None existed before.
  - `hard_1224_part_jazz.yaml` went into `arena_bringup/configs/benchmark/suites/`. Its md5 `ba599816…` matches T048.
  - `md5sum -c hard_1224_scenarios.md5` in the container: all 14 OK.
- **Pre-checks:** nothing was running. dynamic_gap is on `shadow_labels_local` with no local changes. `VMAX = lp("VMAX", 0.25)` (line 214). `xhost +local:root` on :1 worked. The launch file md5 is `dc023a0e`.
- **Ran** from 19:45 to 20:11 EST with T047's exact launch:
  - `start_trials_t041_shadow.launch` with `benchmark_suite:=hard_1224_part_jazz.yaml ped_vmax:=0.25 record_il:=true il_data_root:=/root/il_data/t049_rec il_operator:=dynamicgap_auto`.
  - record_view `second` on :95.
  - `t049/labels_keeper.sh` and `t049/t049_watchdog.sh`: T047's copies with only the path changed.
- **Startup checks:** `/force_factor` 0.0, `/ped_vmax` 0.25, shadow true, `learned_gap_scorer` false, `man_gap` false, projop false, global `obstacle_layer` false.
  - Labels and gap samples at 9.9 / 10.0 Hz.
  - Recording still: `t049/recording_check.jpg`.
  - The watchdog reported "run ended normally"; there was no mbf crash.
- **Scored** with `score_t038.py` (md5 52e3c0dc, run `jazz_hard_1224`). The stage names came out unshortened, so no regroup was needed.
- **RTF per episode:** `t049/rtf_t049.py` computes Δsim/Δwall from each episode's reset to the next begin. Output: `t049/results/rtf_per_episode_jazz_hard_1224.csv`. The clip script's RTFs agree.
- **Clips and video:** `make_clips_t049.py` (T047's script with only the names changed) made 9 contact clips (`t049/clips/`, frame check `t049/clip_frame_check.jpg`) and the full labelled video (163 MB).
- **Uploaded** with `rclone copy` to `gtonedrive:amended_v6v11_1224/hard_1224/jazz/`: `results/`, `clips/`, `full/` and `scripts_and_checks/`. 24 objects, 173 MiB; `check` found 0 differences.

## Results (jazz part, 21 episodes)
| # | stage | contact eps /3 | contacts | min dist m | GOAL / TIMEOUT | RTF (per ep) |
|---|---|---|---|---|---|---|
| 1 | dean_clusters_6x4_tight_sp0.65_v7_nogroups | 3/3 | 7 | 0.04 | 3 / 0 | 0.77 (0.78, 0.77, 0.77) |
| 2 | col_headon_v6_1 | 2/3 | 2 | 0.47 | 3 / 0 | 0.60 (0.60, 0.60, 0.59) |
| 3 | amended_1224_10_boxedin_bc4v3bc8 | 3/3 | 6 | 0.04 | 1 / 2 | 0.57 (0.56, 0.57, 0.57) |
| 4 | amended_1224_9_pinned_v4bc7 | 0/3 | 0 | 0.58 | 3 / 0 | 0.58 (0.58, 0.58, 0.58) |
| 5 | amended_1224_8_crossstream_v4bc7 | 1/3 | 1 | 0.54 | 3 / 0 | 0.58 (0.58, 0.58, 0.58) |
| 6 | amended_1224_2_midcross_v6_h1 (new) | 0/3 | 0 | 0.59 | 3 / 0 | 0.58 (0.58, 0.58, 0.57) |
| 7 | col_singlecross_v6_2_h1 (new) | 0/3 | 0 | 0.71 | 0 / 3 | 0.59 (0.59, 0.59, 0.59) |
| | **total** | **9/21 = 43%** | **16** | | 16 / 5 | 0.60 (879 s sim / 1463 s wall) |

- **This part's contact-episode rate is 9/21 = 43%.** T048 estimated about 62% for these stages, and the 3 kept dense stages carry most of it.
  - Without Dean's stage the rate is 6/18 = 33%.
- **Both hardened `_h1` stages gave 0/3.**
  - midcross_h1 came no closer than 0.59 m.
  - singlecross_h1 came no closer than 0.71 m and timed out in all 3 episodes, ending 5.5 / 1.7 / 1.7 m from the goal. It has a 15 s timeout on a 7.5 m route, so the robot seems to be slowed or held back by the cloned crossers and runs out of time before the crossing.
- **pinned (0/3) and crossstream (1/3)** were below their pooled rates (62% and 50%).
- **Combined rate for the whole hard_1224 suite: not available yet.** Silverbolt's part has no report. T038 failed (agent exit 143) and was re-queued as T040, which has no done file on `origin/ops` as of 20:13 EST.
- **Data:**
  - In the container: `/root/il_data/t049_rec/` (scored, clips, full, video `screen.mkv` 432 MB) and `t049_rec_launch.log`.
  - In ops: `ops/jazz/t049/` (`results.md`, `results/`, `clips/`, scripts, checks, `t049_watchdog.log`).

## Problems / needs
- No blockers.
- **Launch log:** the same benign errors as T047. These are the XmlRpc shutdown noise (24+24 lines), one `PedsimManager._walls_callback` "bad callback" and one `/start_model_visualization` no-response.
- **Suggestion:** `col_singlecross_v6_2_h1` probably needs a longer timeout (for example 25–30 s) to be a fair contact test. The `_h1` hardening did not raise the rate on jazz for either stage.
- **Left behind (new files only):**
  - `~/aditya_il_share/t049/` holds the install staging, scripts, and `upload_full/` (163 MB, duplicates OneDrive).
  - The 7 new jsons and the part yaml are now installed in the container.
