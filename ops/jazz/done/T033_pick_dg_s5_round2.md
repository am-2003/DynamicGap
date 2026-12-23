# T033: round 2 of the dg_s5 checkpoint pick (top 4 of round 1 x 40 episodes)
Status: done (round 2 running in background)
When: 2026-12-22 19:48–20:01 EST on jazz

## Done
1. Round 1 finished: `mgs1222_dg_s5_pick.log` ends with `picked ep0005 -> .../mgs1222_dg_s5_seed0/picked`; no il_pick_ckpt/il_eval_model/roslaunch running, campaign status idle.
2. il_tools: `dynamic_gap` fast-forwarded c2e7ace -> **4734b48** (mgs_bc; "il_pick_ckpt: --min-valid ..., contact time as tie-break"). Changed only `il_tools/il_pick_ckpt` and new `il_tools/eval_plans/mgs1222_heldout.yaml`. Working tree was otherwise clean.
3. Re-ranked round 1 with `--report-only` (table below). Note: `--report-only` re-wrote `<run>/picked` to ep0005 (same pick as before). Copied summary.csv to `ops/jazz/mgs1222_dg_s5_round1_summary.csv`.
4. Created `arena_bringup/configs/benchmark/suites/il_select_v1_x10.yaml` (did not exist before). Diff vs il_select_v1.yaml — only the 4 `episodes` lines:
   ```
   5c5 / 15c15 / 25c25 / 35c35
   <   episodes: 2
   >   episodes: 10
   ```
5. Checked nothing running, then started round 2 at **19:48:22 EST** (container log shows 18:48:23, container clock is 1 h behind host TZ) with the exact command from the task, `--only ep0005,ep0010,ep0015,ep0085 --min-valid 30`.
   Watched ~12 min: ep0005 launched (40 episodes, display :91), 12 episodes completed by 20:00, now in stage 2 (mixed_edge_1). ~55 s/episode.

## Results
Re-ranked round 1 (min-valid 6; left out: ep0050 4 valid, ep0060 0 valid, ep0100 4 valid):

| rank | model | coll eps/valid | contact s/ep | goals |
|---|---|---|---|---|
| 1 | ep0005 | 3/8 | 1.06 | 8 |
| 2 | ep0010 | 3/8 | 2.36 | 8 |
| 3 | ep0015 | 4/8 | 2.84 | 8 |
| 4 | ep0085 | 4/8 | 4.27 | 8 |
| 5 | ep0080 | 5/8 | 5.09 | 8 |
| 6 | ep0065 | 6/8 | 3.55 | 8 |
| 7 | ep0090 | 6/8 | 5.04 | 8 |
| 8 | ep0040 | 6/8 | 5.16 | 8 |
| 9 | ep0025 | 6/8 | 6.67 | 8 |
| 10 | ep0030 | 6/8 | 7.09 | 8 |
| 11 | ep0045 | 7/8 | 7.84 | 8 |
| 12 | ep0070 | 7/8 | 8.21 | 8 |
| 13 | valbest | 7/8 | 8.53 | 8 |
| 14 | ep0035 | 8/8 | 7.21 | 8 |
| 15 | ep0055 | 8/8 | 7.47 | 8 |
| 16 | ep0095 | 8/8 | 9.06 | 8 |
| 17 | ep0020 | 8/8 | 9.33 | 8 |
| 18 | ep0075 | 8/8 | 10.59 | 8 |

**TOP4 = ep0005,ep0010,ep0015,ep0085**

Per model from summary.csv (all success_rate 1.0 where valid, 0 timeouts):

| model | eps | valid | coll eps | contacts | contact time s | goals | mean TTG s | min ped dist m |
|---|---|---|---|---|---|---|---|---|
| ep0005 | 8 | 8 | 3 | 7 | 8.5 | 8 | 57.06 | 0.424 |
| ep0010 | 8 | 8 | 3 | 11 | 18.86 | 8 | 38.93 | 0.055 |
| ep0015 | 8 | 8 | 4 | 10 | 22.75 | 8 | 48.25 | 0.113 |
| ep0020 | 8 | 8 | 8 | 47 | 74.65 | 8 | 62.24 | 0.027 |
| ep0025 | 8 | 8 | 6 | 38 | 53.4 | 8 | 54.18 | 0.037 |
| ep0030 | 8 | 8 | 6 | 32 | 56.69 | 8 | 65.37 | 0.075 |
| ep0035 | 8 | 8 | 8 | 37 | 57.72 | 8 | 52.43 | 0.028 |
| ep0040 | 8 | 8 | 6 | 20 | 41.28 | 8 | 44.0 | 0.005 |
| ep0045 | 8 | 8 | 7 | 38 | 62.72 | 8 | 48.99 | 0.023 |
| ep0050 | 5 | 4 | 3 | 16 | 24.18 | 4 | 53.99 | 0.127 |
| ep0055 | 8 | 8 | 8 | 37 | 59.8 | 8 | 54.93 | 0.059 |
| ep0060 | 1 | 0 | 0 | 0 | 0 | 0 | – | – |
| ep0065 | 8 | 8 | 6 | 17 | 28.42 | 8 | 44.81 | 0.179 |
| ep0070 | 8 | 8 | 7 | 44 | 65.69 | 8 | 49.43 | 0.025 |
| ep0075 | 8 | 8 | 8 | 45 | 84.69 | 8 | 51.56 | 0.007 |
| ep0080 | 8 | 8 | 5 | 25 | 40.75 | 8 | 44.37 | 0.045 |
| ep0085 | 8 | 8 | 4 | 18 | 34.17 | 8 | 47.49 | 0.018 |
| ep0090 | 8 | 8 | 6 | 29 | 40.29 | 8 | 45.81 | 0.021 |
| ep0095 | 8 | 8 | 8 | 39 | 72.45 | 8 | 61.24 | 0.011 |
| ep0100 | 5 | 4 | 2 | 11 | 13.6 | 4 | 37.87 | 0.164 |
| valbest | 8 | 8 | 7 | 38 | 68.2 | 8 | 58.06 | 0.041 |

Round 2:
- Output `/root/il_data/evals/mgs1222_dg_s5_pick_r2`, log `/root/il_data/evals/mgs1222_dg_s5_pick_r2.log`.
- Started 19:48 EST. At ~55 s/episode, 160 episodes ≈ 2.5 h + relaunch overhead; **ETA ~22:30 EST** (task's ~3.5 h estimate gives ~23:20 at the latest).

## Problems / needs
- None blocking. `ep0005/launch.log` has the usual startup tracebacks (pedsim_agents `wait_for_message /reset_start`, mbf `move_base_legacy_relay` dynamic_reconfigure timeout, task_generator `srv_start_model_visualization`); round 1's launch.log had them too, and episodes are progressing normally.
- Round 1 had short/crashed runs for ep0050, ep0060, ep0100 (≤5 episodes); now excluded by --min-valid.
- Pedsim VMAX not checked in this task.
