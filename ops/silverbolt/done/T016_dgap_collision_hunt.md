# T016: where does plain DynamicGap collide? Survey several environments
Status: done. All phases ran, but one C2 launch crashed (planner segfault) and I did not re-run it, per the task. At 0.5, sg5 has 1 partial episode and sg7 has no valid episode.
When: 2026-12-18 18:55–21:00 EST on silverbolt (container clock is CST, 1 h earlier)

## Done
- Before starting, checked nothing was running. Campaign status said "nothing running", and no roslaunch/rosmaster/il_eval was found.
  One stray `move_base_legacy_relay.py` (pid 1663454) has been there since Dec 14. It was also there during T014/T015. I left it alone.
- Sub-suites in `arena_bringup/configs/benchmark/suites/`. The stage blocks are copied text-for-text. The only change is `episodes: 1 -> 3` in the eval suite. Timeouts are kept (120 s eval, 180 s crowd). These suites have no seeds.
  - `il_dgap_hunt_eval.yaml`: v3, v7, v10, sg11, sg5, sg7 from il_eval_heldout_v2.yaml, 3 eps each.
  - `il_dgap_hunt_crowd100.yaml` and `il_dgap_hunt_crowd150.yaml`: 100p/150p_scatter_0/1 from il_crowd_v2.yaml, 1 ep each. 150p is in a separate suite so that it could be skipped.
- Each run used the same launch as T015, detached and recorded:
  `roslaunch arena_bringup start_trials.launch tm_modules:=benchmark benchmark_suite:=<suite> ped_vmax:=<v> record_il:=true il_data_root:=/root/il_data/dgap_hunt_<phase> il_operator:=dynamicgap_auto`
  The relaunch line shows `local_planner:=dgap man_gap:=False`. The `/ped_vmax` and `.../default_actor_config/VMAX` rosparams were checked during each phase: 0.25 in A/B, 0.5 in C.
  Wall times: A 17 min, B 100p 10 min, B 150p 49 min (A+B 1 h 16 min, under 3 h, so 150p was run), C1 8 min, C2 26 min.
- Scoring: `ops/silverbolt/t016/score_positions_v2_contacts.py` (in the container at `/root/il_data/tools/t016_score_positions_v2_contacts.py`).
  It is the T015 scorer with the same rules (0.55 m centre distance, contacts > 0.5 s apart). It also writes a per-contact CSV with each contact's absolute sim time.
  I checked that it gives byte-identical metrics to the T015 scorer on the T015 DynamicGap session.
- Phase C: copied `constants.py` to `constants.py.bak_t016` with `cp -p` (md5 c8f19943cd6d48abe243434681998be8). Set line 214 to `VMAX = lp("VMAX", 0.5)`, checked with grep, diff and a syntax check,
  and launched with `ped_vmax:=0.5`. **Afterwards I restored the file from the .bak (`cp -p`). grep shows `214:    VMAX = lp("VMAX", 0.25)`, and the md5 is c8f19943cd6d48abe243434681998be8, identical to before the task (cmp with .bak OK).**
  The .bak is left in place.
- Partial results were written to `ops/silverbolt/t016_partial.md` after each phase. Nothing is left running.

## Results
"Contact" uses the T015 rule: robot-to-ped centre distance ≤ 0.55 m. cf = goal and 0 contacts. Times are sim seconds.

### Phase A: held-out eval, ped speed 0.25, 3 eps each
Session `/root/il_data/dgap_hunt_A_v025/il_gap_selection/dgap_26-12-18_17-56-30_il_eval_v3_50ped_bottom_left/` (ep 0–17)

| stage | goal | time to goal s | contacts | contact s | closest m | cf |
|---|---|---|---|---|---|---|
| v3_50ped_bottom_left | 3/3 | 66.5 / 24.5 / 27.0 | 1 | 0.50 | 0.470 | 2/3 |
| v7_50ped_bottom_right | 3/3 | 30.5 / 44.5 / 35.0 | 0 | 0 | 0.690 | 3/3 |
| v10_50ped_bottom_right | 3/3 | 19.5 / 19.0 / 25.0 | 0 | 0 | 0.800 | 3/3 |
| sg11_50ped | 3/3 | 26.5 / 21.0 / 26.5 | 1 | 0.47 | 0.458 | 2/3 |
| sg5_35ped_shelves | 3/3 | 39.5 / 38.5 / 39.5 | 0 | 0 | 0.579 | 3/3 |
| sg7_35ped_shelves | 3/3 | 49.5 / 55.0 / 57.5 | 4 | 1.57 | 0.433 | 1/3 |
| **total** | 18/18 | | **6** | 2.54 | 0.433 | 14/18 |

### Phase B: il_crowd_v2 100p/150p, ped speed 0.25, 1 ep each
Sessions: `/root/il_data/dgap_hunt_B_v025_100p/il_gap_selection/dgap_26-12-18_18-14-04_il_crowd_v2_100p_scatter_0/` and `/root/il_data/dgap_hunt_B_v025_150p/il_gap_selection/dgap_26-12-18_18-25-23_il_crowd_v2_150p_scatter_0/`

| stage | outcome | time s | contacts | contact s | closest m | cf | rtf |
|---|---|---|---|---|---|---|---|
| 100p_scatter_0 | goal | 41.0 | 1 | 0.19 | 0.527 | no | 0.19 |
| 100p_scatter_1 | goal | 60.5 | 1 | 0.50 | 0.434 | no | 0.19 |
| 150p_scatter_0 | goal | 64.5 | **12** | 5.98 | **0.005** | no | 0.08 |
| 150p_scatter_1 | **timeout** (180.5 s, ended 6.41 m from goal) | - | **65** | 47.61 | **0.036** | no | 0.08 |

### Phase C: ped speed 0.5
C1 il_crowd_v2_lowdens. Session `/root/il_data/dgap_hunt_C_v05_lowdens/il_gap_selection/dgap_26-12-18_19-16-16_il_crowd_v2_050p_scatter_0/`

| stage | outcome | time s | contacts | contact s | closest m | cf | at 0.25 (T015) |
|---|---|---|---|---|---|---|---|
| 050p_scatter_0 | goal | 20.5 | 0 | 0 | 1.224 | yes | goal 22.0, 0 contacts, 0.99 m |
| 050p_scatter_1 | goal | 46.5 | 0 | 0 | 0.883 | yes | goal 21.5, 0, 1.49 m |
| 075p_scatter_0 | goal | 57.0 | 2 | 0.70 | 0.490 | no | goal 29.0, 0, 1.10 m |
| 075p_scatter_1 | goal | 51.5 | 2 | 1.98 | **0.152** | no | goal 35.5, 0, 0.64 m |

C2 held-out eval suite again. Session `/root/il_data/dgap_hunt_C_v05_eval/il_gap_selection/dgap_26-12-18_19-27-25_il_eval_v3_50ped_bottom_left/`

| stage | goal | time to goal s | contacts | contact s | closest m | cf |
|---|---|---|---|---|---|---|
| v3_50ped_bottom_left | 3/3 | 37.5 / 24.5 / 33.5 | 1 | 0.09 | 0.547 | 2/3 |
| v7_50ped_bottom_right | 3/3 | 38.5 / 38.0 / 44.0 | 1 | 0.26 | 0.514 | 2/3 |
| v10_50ped_bottom_right | 3/3 | 23.5 / 17.5 / 26.0 | 1 | 1.15 | 0.476 | 2/3 |
| sg11_50ped | 3/3 | 31.0 / 38.5 / 30.5 | 1 | 0.53 | 0.439 | 2/3 |
| sg5_35ped_shelves | ep 12: **move_base_flex segfault** 36.2 s into the episode (0 contacts and closest 0.681 m up to then). Ep 13–14 invalid | | | | | |
| sg7_35ped_shelves | ep 15–17 invalid (no planner running) | | | | | |

### Collisions per environment (number of contacts / episodes run)
| environment | ped 0.25 | ped 0.5 |
|---|---|---|
| il_crowd_v2 150p_scatter_0/1 | **77 / 2 eps, deep (0.005 m), 1 timeout** | not run |
| il_crowd_v2 100p_scatter_0/1 | 2 / 2 eps, shallow (0.43, 0.53 m) | not run |
| il_crowd_v2 075p_scatter_0/1 | 0 / 2 eps (T015) | **4 / 2 eps, one deep (0.152 m, 1.03 s)** |
| il_crowd_v2 050p_scatter_0/1 | 0 / 2 eps (T015) | 0 / 2 eps |
| sg7_35ped_shelves | 4 / 3 eps, shallow (0.43–0.50 m), same spot ~50 s in | no valid data |
| v3_50ped_bottom_left | 1 / 3 eps (0.470 m) | 1 / 3 (0.547 m) |
| sg11_50ped | 1 / 3 eps (0.458 m) | 1 / 3 (0.439 m) |
| v7_50ped_bottom_right | 0 / 3 | 1 / 3 (0.514 m) |
| v10_50ped_bottom_right | 0 / 3 | 1 / 3 (0.476 m, 1.15 s) |
| sg5_35ped_shelves | 0 / 3 | planner segfault in ep 12 |

**Answer: yes, plain DynamicGap collides.**
- It collides clearly in the **150-ped crowd**. There are 77 contacts, many below 0.1 m, and 150p_scatter_1 times out stuck 6.4 m from the goal.
- At **ped speed 0.5 with 75 peds** (075p_scatter_1) there is one deep contact: 0.152 m for 1.03 s.
- Everywhere else, contacts are grazing (closest 0.43–0.55 m centre distance, at most 1.15 s). They happen in about 1 of 3 episodes on most held-out stages and are repeatable on sg7 at 0.25.
- The 0.5 speed roughly doubles the grazing rate on the held-out stages: 4 contacts in 12 valid episodes, against 2 in 12 at 0.25 on the same four stages.
- A planner crash also happened once: move_base_flex segfaulted in sg5 at ped speed 0.5.

### Contacts to snapshot (session, episode, sim time = absolute bag/sim clock; t = time into the episode)
| phase / session | stage | ep | t s | sim time s | length s | min m |
|---|---|---|---|---|---|---|
| A `dgap_hunt_A_v025/.../dgap_26-12-18_17-56-30_...` | v3 | 0 | 58.34 | 63.58 | 0.50 | 0.470 |
| A | sg11 | 11 | 18.94 | 363.18 | 0.47 | 0.458 |
| A | sg7 | 16 | 50.62 / 51.55 | 588.38 / 589.30 | 0.32 / 0.40 | 0.489 / 0.496 |
| A | sg7 | 17 | 49.79 / 51.03 | 642.53 / 643.78 | 0.50 / 0.35 | 0.433 / 0.481 |
| B100 `dgap_hunt_B_v025_100p/.../dgap_26-12-18_18-14-04_...` | 100p_0 | 0 | 39.66 | 45.00 | 0.19 | 0.527 |
| B100 | 100p_1 | 1 | 29.53 | 75.88 | 0.50 | 0.434 |
| B150 `dgap_hunt_B_v025_150p/.../dgap_26-12-18_18-25-23_...` | 150p_0 | 0 | 9.63 | 14.87 | 0.82 | 0.026 |
| B150 | 150p_0 | 0 | 55.46 | 60.70 | 1.59 | **0.005** |
| B150 | 150p_1 | 1 | 101.03 | 170.77 | 2.53 | 0.048 |
| B150 | 150p_1 | 1 | 117.72 | 187.47 | 2.41 | 0.055 |
| B150 | 150p_1 | 1 | 123.97 | 193.72 | 0.94 | 0.036 |
| B150 | (all 77) | 0–1 | | | | see `t016/B_v025_150p_contacts.csv` |
| C1 `dgap_hunt_C_v05_lowdens/.../dgap_26-12-18_19-16-16_...` | 075p_0 | 2 | 23.05 / 43.50 | 95.23 / 115.69 | 0.46 / 0.24 | 0.490 / 0.521 |
| C1 | 075p_1 | 3 | 9.78 | 138.96 | 0.95 | 0.452 |
| C1 | 075p_1 | 3 | 33.18 | 162.37 | 1.03 | **0.152** |
| C2 `dgap_hunt_C_v05_eval/.../dgap_26-12-18_19-27-25_...` | v3 | 2 | 11.42 | 78.81 | 0.09 | 0.547 |
| C2 | v7 | 5 | 22.55 | 199.93 | 0.26 | 0.514 |
| C2 | v10 | 6 | 11.75 | 233.13 | 1.15 | 0.476 |
| C2 | sg11 | 9 | 1.99 | 290.37 | 0.53 | 0.439 |
| C2 (planner segfault) | sg5 | 12 | 36.2 | 424.6 (last cmd_vel) | - | - |

CSVs (metrics + contacts for every phase): `ops/silverbolt/t016/{A_v025,B_v025_100p,B_v025_150p,C_v05_lowdens,C_v05_eval}_{positions,contacts}.csv`. The same files are in the container as `/root/il_data/dgap_hunt_*/metrics_positions_t016*.csv`.
Launch logs: `/root/il_data/t016_{A_v025,B_v025_100p,B_v025_150p,C_v05_lowdens,C_v05_eval}_launch.log`.

## Problems / needs
- **move_base_flex segfault (C2, ped 0.5).** The log `/root/il_data/t016_C_v05_eval_launch.log` line 1081 says:
  `[rto/move_base_flex-5] process has died [pid 1938055, exit code -11, cmd .../mbf_costmap_nav ...]`. Its stdout log is empty and there is no backtrace.
  From the bag, the last /rto/cmd_vel was at sim 424.60 (sg5 ep 12, 36.2 s in, robot near (21.0, 7.5)). After that the robot kept the last command (vx −0.12, vy −0.74), also after each reset.
  This invalidates ep 13–17: the sg5 "contacts" of 0.011/0.022 m and all of sg7's timeouts come from this. Per the task, I did not restart it.
  To get sg5/sg7 at 0.5, re-run just those 2 stages. That takes about 15 min wall, and the constants.py switch would have to be done again. It needs a new task.
  None of the other T016 launches had a non-master process die.
- 150p_scatter_1 is a real timeout, not a crash. The log shows `REACHED 180`, and /rto/cmd_vel runs at about 10 Hz with no gap over 2 s up to sim 250.2.
  Meanwhile the robot shuffled around (17–21, 13–15) inside the crowd. The 150p recording was split into `session_0.bag` (2.1 GB, up to sim 178.26) and `session_1.bag` (0.9 GB, the rest).
  The scorer (il_bags) reads both. If you snapshot contacts after sim 178.3 (ep 1 from t ≈ 108.5 s on), they are in `session_1.bag`.
- Contact = centre distance ≤ 0.55 m (T015 rule), so contacts at 0.43–0.55 m are near-misses or grazes. The deep ones (< 0.2 m) are the 150p contacts and C1 075p_scatter_1 ep 3.
- Scoring the 2.1 GB 150p bag took about 25 min because it competed with the C1/C2 sims for CPU. My client-side wait timed out, but the scorer process in the container finished normally.
  The scorer leaves wall_s/rtf blank for the last episode of each session. Rtf values quoted above were computed by hand from the episodes.csv `begin` rows.
- Left in place, not deleted: `constants.py.bak_t016` beside constants.py, and the 3 new suite yamls (untracked in arena-rosnav).
  Data is about 4 GB under `/root/il_data/dgap_hunt_*`. Nothing was uploaded, because the task did not ask for it.
- The stray `move_base_legacy_relay.py` (pid 1663454, running since Dec 14) is still running inside the container. It is harmless as far as I can tell. Restarting the container would clear it.
