# T047: merged 25-stage suite; jazz test pass on the 10 T046 stages
Status: done
When: 2026-12-24 18:30–19:35 EST on jazz

## Done
- **Built the suite** with `ops/jazz/t047/make_merged_t047.py`. It wrote three files, each with a header comment that gives every stage's peds, timeout, scenario md5 and source:
  - `amended_v6v11_canon_1224.yaml`: 25 stages, 3 episodes each.
  - `amended_v6v11_canon_1224_part_jazz.yaml`: group 1, the 10 T046 stages.
  - `amended_v6v11_canon_1224_part_silverbolt.yaml`: groups 2–5, 15 stages.
- **Stage order:** peds ascend within each group, and ties keep the task order.
  - Group 2 starts with `col_singlecross_bc5_1` (35 peds); the other drafts have 50.
  - In group 5, the four 35-ped v5 stages come before `il_eval_v11_50ped_bottom_left_fg3` (50).
  - Dean v7 nogroups has 41 peds; all T046 and summer stages have 50.
  - Timeouts: 120 s for T046, 15 s for the drafts, 120 s for Dean, 30 s for summer, and 120/120/120/110/110 s for the v5 stages.
- **Sources checked by md5:**
  - T046 scenarios in the container = `ops/jazz/t046/scenarios`.
  - The drafts = `ops/jazz/t045/scenarios`.
  - Dean = `a0b0a712…`.
  - Summer from `gtonedrive:canonical_summer_video/scenarios/` = `ops/silverbolt/t035/scenarios`.
  - jazz's v5 jsons = `gtonedrive:best_case_MGS_scenarios_1221_v5/scenarios/`.
- **Installed in the container, new files only** (checked that each did not exist first):
  - The 3 suites in `arena_bringup/.../suites/`.
  - The 4 scenarios jazz lacked: Dean and the 3 summer ones.
  - `md5sum -c` of all 25 scenario files in the container: OK.
- **Copied and uploaded:**
  - Copies in `ops/jazz/t047/`: the suites, `amended_v6v11_canon_1224_scenarios.md5` and `scenarios/`.
  - Uploaded with `rclone copy` to `gtonedrive:amended_v6v11_1224/merged/`: suite, parts, md5 list, 25 scenarios and the builder script.
- **Compared with silverbolt's T037 report:** all 15 of its scenario md5s equal mine.
  - Its part yaml (`d51f9c81…`) differs from mine (`0ac1ba31…`) only in the Dean stage name, which it calls `dean_clusters_v7_nogroups`.
- **Ran `..._part_jazz.yaml`** from 18:33 to 19:12 EST with T046's exact commands; only the suite name and data root `/root/il_data/t047_rec` changed. This was:
  - `start_trials_t041_shadow.launch` (md5 dc023a0e)
  - record_view `second` on :95
  - `t047/labels_keeper.sh` and `t047/t047_watchdog.sh`, which are T046's copies with only the path changed.
- **Pre-checks before the run:**
  - Nothing was running.
  - dynamic_gap is on `shadow_labels_local` with no local changes.
  - `VMAX = lp("VMAX", 0.25)`.
  - `xhost +local:root` on :1 succeeded.
- **Live checks during the run:**
  - `/force_factor` 0.0, `/ped_vmax` 0.25, shadow true, `learned_gap_scorer` false, `man_gap` false, `projection_operator` false, global `obstacle_layer` false.
  - `/rto/model_score_labels` and `/rto/manual_gap_sample` both ran at 10.0 Hz.
  - Recording still: `t047/recording_check.jpg`.
  - The watchdog reported "run ended normally"; there was no mbf crash.
- **Scored** with `score_t038.py` (md5 52e3c0dc, run `jazz_merged_canon`).
  - As in T046, the scorer shortens v6/v11 stage names, so `t047/regroup_t047.py` regrouped the CSVs by scenario file.
  - The raw output is in `t047/results/raw/` and in the container at `t047_rec/scored/`.
- **Clips and video:** `make_clips_t047.py` (make_clips_t046 with the t047 names and the merged suite name in the banner) made 10 contact clips in `t047/clips/` (frame check `t047/clip_frame_check.jpg`) and the full labelled video (271 MB).
- **Uploaded** results, clips, scripts and the full video to `gtonedrive:amended_v6v11_1224/merged/jazz/`: 28 objects, 283 MiB.

## Results (jazz, 30 episodes, RTF 0.56)
| # | stage | contact eps /3 | contacts | min dist m | GOAL / TIMEOUT |
|---|---|---|---|---|---|
| 1 | amended_1224_1_startcrowd_v6 | 1/3 | 1 | 0.55 | 3 / 0 |
| 2 | amended_1224_2_midcross_v6 | 1/3 | 1 | 0.54 | 3 / 0 |
| 3 | amended_1224_3_latecross_v6 | 0/3 | 0 | 0.56 | 3 / 0 |
| 4 | amended_1224_4_turncross_v6 | 0/3 | 0 | 0.55 | 3 / 0 |
| 5 | amended_1224_5_nwstream_v11 | 2/3 | 2 | 0.49 | 3 / 0 |
| 6 | amended_1224_6_cornerstop_v11 | 0/3 | 0 | 0.59 | 3 / 0 |
| 7 | amended_1224_7_swcross_v11 | 0/3 | 0 | 0.67 | 3 / 0 |
| 8 | amended_1224_8_crossstream_v4bc7 | 2/3 | 5 | 0.38 | 3 / 0 |
| 9 | amended_1224_9_pinned_v4bc7 | 2/3 | 3 | 0.47 | 3 / 0 |
| 10 | amended_1224_10_boxedin_bc4v3bc8 | 2/3 | 3 | 0.29 | 1 / 2 |
| | **total** | **10/30 = 33%** | **15** | | 28 / 2 |

- **jazz's share: 10/30 = 33%.** T046 had 36% on the same stages with 5 episodes. Stages 3, 4, 6 and 7 had 0/3, but all four came within 0.55–0.67 m.
- **Combined 25 stages (jazz + silverbolt T037): 21/75 episodes with a contact = 28%, with 54 contacts.**
  - Without Dean's v7 stage (3/3, 30 contacts) the rate is **18/72 = 25%**.
  - Baselines on this setup: best_case v5 6/50 = 12%; Ewan's 50ped_daniel 5/50 = 10%, both with and without dyn agents in the global planner.
  - So the merged suite has about 2.3–2.8× the contact-episode rate of the baselines.
- **md5 list** (all 25 also in `t047/amended_v6v11_canon_1224_scenarios.md5`):
  - amended_1224_1_startcrowd_v6 `076fc265cc314069c8422d238b4d3ccd`
  - amended_1224_2_midcross_v6 `aa167a6b7a96ce15c347f4f21663957e`
  - amended_1224_3_latecross_v6 `4441d3b4fd75aa5ad5ef2d3c5d6df541`
  - amended_1224_4_turncross_v6 `45fa593c76b666ce5d7e7d6dde8a060e`
  - amended_1224_5_nwstream_v11 `3817ea49b828b2f19ee6b8c0c1d587af`
  - amended_1224_6_cornerstop_v11 `446fbff8ccbc5077785cfd64cabb6812`
  - amended_1224_7_swcross_v11 `c3f0bf16b04a9f2bce00c547502f74a7`
  - amended_1224_8_crossstream_v4bc7 `0d4e7d367c3acdd742de5d6c6fd3e6e4`
  - amended_1224_9_pinned_v4bc7 `66d33823f7419d911193854776d283ad`
  - amended_1224_10_boxedin_bc4v3bc8 `8b5e81a047446e8f5e5720e816fd7026`
  - The other 15 are identical to silverbolt's T037 list, starting with col_singlecross_bc5_1 `428668d4…`.
- **Suite md5s:**
  - full `6e5207f65c0fe39c17da644f267eea3e`
  - part_jazz `5cb9d6eaf56783e326c047df596b7ff1`
  - part_silverbolt `0ac1ba31b2834336ebece8d76ddd8e48`

## Problems / needs
- No blockers.
- **Overwrote my own copies:** I replaced my ops copies `t047/results/{episodes,contacts}_jazz_merged_canon.csv`, made minutes earlier, with the regrouped versions. The raw files are intact in `t047/results/raw/`, in the container and on OneDrive.
- **Left behind (new files only):**
  - In the container: 3 suite yamls, 4 scenario jsons and `/root/il_data/t047_rec/`.
  - Staging copies a human may move to `_discarded`: `~/aditya_il_share/t047/{src_summer,src_v5 (empty),upload_full (271 MB, duplicates OneDrive)}`.
- **Launch log errors:** it contains the usual XmlRpc shutdown noise, as in T046. At startup there was also a one-off `PedsimManager._walls_callback` "bad callback" and a `/start_model_visualization` no-response error. Neither had any visible effect.
