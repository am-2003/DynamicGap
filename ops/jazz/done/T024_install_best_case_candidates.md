# T024: build + install best_case_MGS_candidates_1221.yaml (files only, no sims)
Status: done
When: 2026-12-21 ~11:20 on jazz

## Done
- No sim started or stopped. Container was idle the whole time (`run_campaign.sh status`: nothing running; no roslaunch/il_eval).
- Base suite downloaded from am-2003/DynamicGap@0c2f019 (20 snapshot stages, gru_learn, timeout 40).
- All 20 scenario JSONs already exist in `worlds/gru_learn/scenarios/` and **md5-match** the repo copies at 0c2f019. Nothing copied.
- Searched scenario files and all suites for "50ped" + "11" (see below). Both v11 and sg11 are shelf-free → added both.
- Added the 3 generated crowd stages (JSONs already in the container from T016/T018).
- Dropped the 5 lowest-ranked to keep 20: il_snapshots_v2_13, _12, _15, _17, _18.
- Every stage checked: **0 static obstacles**, map gru_learn, 1 episode. The YAML parses and has 20 stages.
- Installed to `/root/arena_ws/src/arena/arena-rosnav/arena_bringup/configs/benchmark/suites/best_case_MGS_candidates_1221.yaml`
  (md5 f6925c3c…). No earlier file of that name existed, so nothing needed moving to to_be_deleted.
- Copied to `ops/jazz/best_case/`: the suite plus the 5 scenario JSONs not in the repo's snapshot_envs/scenarios
  (`0_50ped_middle_start_v11.json`, `smartgap_scenario11.json`, `il_crowd_v1_050p_cross_0.json`, `il_crowd_v1_050p_mixed_0.json`,
  `il_crowd_v2_075p_scatter_1.json`). They are md5-identical to the container copies.
- `rosrun dynamic_gap il_keep --help` works (rc 0). The k/n RViz patch is applied: `continuous_gap_selection_tool.cpp` has `il_keep/keep`, and
  `devel/.private/rviz_plugins/lib/librviz_plugins.so` (built 2026-12-13 22:02:11, 8 s after the source edit) contains the `il_keep/` strings.

## Results
Final stage list (in order: 50-ped stages first, the 75-ped one last):

| # | stage | source | peds | timeout |
|---|---|---|---|---|
| 1 | il_dgap_fail_v2_06 | snapshot (0c2f019 list) | 50 | 40 |
| 2 | il_snapshots_v2_08 | snapshot | 50 | 40 |
| 3 | il_dgap_fail_v2_08 | snapshot | 50 | 40 |
| 4 | il_dgap_fail_v2_01 | snapshot | 50 | 40 |
| 5 | il_snapshots_v2_09 | snapshot | 50 | 40 |
| 6 | il_snapshots_v2_07 | snapshot | 50 | 40 |
| 7 | il_dgap_fail_v2_07 | snapshot | 50 | 40 |
| 8 | il_dgap_fail_v2_03 | snapshot | 50 | 40 |
| 9 | il_snapshots_v2_22 | snapshot | 50 | 40 |
| 10 | il_snapshots_v2_20 | snapshot | 50 | 40 |
| 11 | il_snapshots_v2_06 | snapshot | 50 | 40 |
| 12 | il_snapshots_v2_05 | snapshot | 50 | 40 |
| 13 | il_dgap_fail_v2_05 | snapshot | 50 | 40 |
| 14 | il_snapshots_v2_23 | snapshot | 50 | 40 |
| 15 | il_snapshots_v2_21 | snapshot | 50 | 40 |
| 16 | il_eval_v11_50ped_bottom_left | 50ped v11 (held-out eval) | 50 | 90 (was 120) |
| 17 | il_eval_sg11_50ped | smartgap scenario 11 (held-out eval) | 50 | 90 (was 120) |
| 18 | il_crowd_v1_050p_cross_0 | generated, T016 | 50 | 90 (was 180) |
| 19 | il_crowd_v1_050p_mixed_0 | generated, T016 | 50 | 90 (was 180) |
| 20 | il_crowd_v2_075p_scatter_1 | generated, T018 | 75 | 90 (was 180) |

**50ped / 11 findings** (all on gru_learn, which is open; the shelves elsewhere come only from static obstacles):

| item | file | suites | map | peds | static | timeout | robot start → goal |
|---|---|---|---|---|---|---|---|
| stage il_eval_v11_50ped_bottom_left | `gru_learn/scenarios/0_50ped_middle_start_v11.json` (md5 e296df92…) | il_eval_heldout_v1, il_eval_heldout_v1_dbg, il_eval_heldout_v2 | gru_learn | 50 | 0 | 120 | (14.7,13.4) → (7.7,7.7) |
| stage il_eval_sg11_50ped | `gru_learn/scenarios/smartgap_scenario11.json` (md5 fdd79328…) | il_eval_heldout_v1, il_eval_heldout_v1_dbg, il_eval_heldout_v2 | gru_learn | 50 | 0 | 120 | (14.2,13.4) → (2,5.9) |

- No other file or stage matches both "50ped" and "11". Other 50ped scenario files found are v2/v4/v6/v8 in `/root/il_data/dagger_r*/…/scenarios/`, plus eval
  output folders (`repeat_sg11_50ped_hg_iwr_r14` videos, `il_eval_v3_50ped_bottom_left` data), which are not scenarios.
- Neither v11 nor sg11 is in the repo's `il_tools/snapshot_envs/scenarios/` at 0c2f019. Copies are in ops/jazz/best_case/.
- Pedsim.VMAX is still 0.25 (constants.py:214).

**Commands for Aditya** (X display is :1; run `DISPLAY=:1 xhost +local:root` on the host first if RViz can't open):
```
# 1. keep/skip service (serves every ROS relaunch). Keep list: /root/share/snapshots/keep.txt unless --keep-file is given
docker exec -d il_aditya bash -ic 'rosrun dynamic_gap il_keep --loop --keep-file /root/share/snapshots/best_case_MGS_1221_keep.txt'
# 2. launch the suite, detached, with manual gap selection
docker exec -d il_aditya bash -ic 'roslaunch arena_bringup start_trials.launch man_gap:=true tm_modules:=benchmark benchmark_suite:=best_case_MGS_candidates_1221.yaml ped_vmax:=0.25 > /root/il_data/best_case_MGS_candidates_1221_launch.log 2>&1'
#    in RViz, with the gap selection tool active: k = keep the stage on screen, n = skip to the next
# 3. stop
docker exec il_aditya pkill -INT -f benchmark_resume:=true
docker exec il_aditya pgrep -af roslaunch        # wait until this prints nothing
docker exec il_aditya pkill -f il_tools/il_keep
```

## Problems / needs
- None blocking.
- Notes: the timeouts for v11/sg11 (120 s) and the crowd stages (180 s) were capped at 90 s as the task asked. With ped speed 0.25, a long crowd route
  (cross_0 ≈ 13.5 m, scatter_1 ≈ 15 m) driven slowly by hand could hit 90 s.
- The suite header comment names the drops, the additions and why, and says the 75-ped stage is last because of the RViz stale-circle issue.
