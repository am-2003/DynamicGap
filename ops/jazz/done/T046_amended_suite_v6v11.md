# T046: amended 10-stage suite (v6/v11-like collisions, scattered, fg3) and test
Status: done
When: 2026-12-24 16:40–18:15 EST on jazz

## Done
- **Built** `amended_v6v11_1224.yaml` (5 episodes, 120 s, header comment per stage) and 10 scenarios `amended_1224_<n>_<type>_<source>.json` with `ops/jazz/t046/make_amended_t046.py` + `install_t046.py`.
  - They are new files in arena_bringup `suites/` and `gru_learn/scenarios/`; nothing was overwritten.
  - Copies are in `ops/jazz/t046/` (`scenarios/`, previews `previews_1to5.png` / `previews_6to10.png`).
  - Each json has a `_comment` saying how it was built.
- **All stages:** 50 peds, open gru_learn, robot ≥ 1 m from every ped at spawn, route 12.1–16.0 m.
  - **fg3:** the goal is moved along the route (a ±60° fan from the source goal) until no spawn or waypoint is within 3 m. Any points still inside 3 m are pushed out to 3.05 m: 1–7 per v6/v11 stage, 14–23 per draft stage.
- **Stages 1–7 (v6 ×4, v11 ×3):**
  - The source crowd keeps its start. Every ped's spawn and waypoints are jittered (seeded, σ 1 m), except the peds that made the recorded contacts.
  - On top of that, "situation peds" recreate chosen T045 contacts on the new route: same distance from the start, same relative heading as the contacting ped, timed at 0.30 m/s to arrive between the robot's expected arrival and the source contact time.
  - Why: under the static-map planner the robot drives the straight start→goal line, not the bent routes of the Ewan runs. So the v11 north-west corner stream, for example, is placed where the new route crosses it, at 7–8 m.
  - To keep 50 peds, the same number of peds farthest from the route were removed.
- **Stages 8–10:** grown from the T045 drafts.
  - Each keeps the draft's robot start and the draft peds within 6 m of it. The goal is extended to 12 m (fg3).
  - The rest of the route is filled with `il_crowd_scenarios` peds (`--goal-free 3`): one third in a layout of the stage's type (cross / cluster / edgemill), the rest route_scatter.
- **Ran** with T045/T044's exact launch (`start_trials_t041_shadow.launch`, data `/root/il_data/t046_rec`, record_view, labels_keeper, T044 watchdog), 16:51–18:00 EST.
  - Startup checks: shadow true, ff 0.0, ped_vmax 0.25, global obstacle_layer false, projop false, labels and gap samples at 10 Hz, recording OK.
  - The watchdog reported "run ended normally" (no mbf crash).
- **Scored** with `score_t038.py`. It shortens stage names containing v6/v11, so `results/*.csv` are regrouped by scenario file with episodes numbered 0–4. The raw output is in `/root/il_data/t046_rec/scored/` and on OneDrive as `raw_score_t038_*`.
- **18 contact clips** (T043 overlay, stage name in the banner) plus the full labelled video (472 MB).
- **Uploaded** with `rclone copy` to `gtonedrive:amended_v6v11_1224/` (suite, scenarios, results, clips, full, scripts): 45 objects, 494 MiB.

## Results
| # | stage | source / type | peds | route m | contact eps /5 | min dist m | goals |
|---|---|---|---|---|---|---|---|
| 1 | amended_1224_1_startcrowd_v6 | v6, start crowd (T5/T4) | 50 | 16.0 | 2 | 0.49 | 5 |
| 2 | amended_1224_2_midcross_v6 | v6, middle crossing (T1/T2) | 50 | 15.1 | 2 | 0.54 | 5 |
| 3 | amended_1224_3_latecross_v6 | v6, late crossings near old goal (T2/T4) | 50 | 15.9 | 1 | 0.51 | 5 |
| 4 | amended_1224_4_turncross_v6 | v6, crossings at the source turn (T2/T4) | 50 | 15.6 | 0 | 0.61 | 5 |
| 5 | amended_1224_5_nwstream_v11 | v11, NW crossing stream (T1) | 50 | 12.2 | 2 | 0.14 | 5 |
| 6 | amended_1224_6_cornerstop_v11 | v11, braking at the corner (T5/T1) | 50 | 13.0 | 2 | 0.45 | 5 |
| 7 | amended_1224_7_swcross_v11 | v11, stream from the right + start crowd (T1) | 50 | 13.7 | 0 | 0.60 | 5 |
| 8 | amended_1224_8_crossstream_v4bc7 | crossing stream (v4, bc7), draft col_crowdcross_v11_2 | 50 | 12.2 | 2 | 0.47 | 5 |
| 9 | amended_1224_9_pinned_v4bc7 | pinned in a cluster (v4, bc7), draft col_stopped_v11_1 | 50 | 12.2 | 3 | 0.36 | 4 + 1 TIMEOUT |
| 10 | amended_1224_10_boxedin_bc4v3bc8 | dithering/boxed in (bc4), draft col_singlecross_bc5_1 | 50 | 12.1 | 4 | 0.50 | 5 |

- **Overall: 18 of 50 episodes with contact (36%)**, against Abdel's target of about 30%. There were 25 contacts, and 49 of 50 episodes reached the goal.
- **Nothing was replaced.** Stages 4 and 7 had 0/5, but their min distance was 0.61 and 0.60 m, below the 0.7 m threshold. If you want them to produce contacts, they are the ones to make harder.
- Several contacts involve the added situation peds (agent148/149), so the recreation works.
- Stages 8–10 carry most of the contacts (9 of 15 episodes). Stage 9 (pinned) is the hardest: min 0.36 m and one TIMEOUT.
- Files: `ops/jazz/t046/results.md`, `results/`, `clips/`, `recording_check.jpg`, `clip_frame_check.jpg`. Data: `/root/il_data/t046_rec/`.

## Problems / needs
- No blockers.
- My mistake, no harm done: one `docker cp` ran from the wrong folder and briefly created `ops/jazz/t045/results/`; I moved it to `t046/results/`. I also replaced my ops copies of the two scored CSVs with the regrouped versions. The originals are intact in the container and on OneDrive.
- Stages 8 and 9 both start from v11-corner drafts. Those were the best-reproducing T1 and T5 drafts, so their start areas look alike; the type-specific fill is what makes them differ.
- T045's own report file still says "failed (agent exited without writing a report)", although its `results.md` and `collision_types.md` are complete. A human may want to fix that status line.
