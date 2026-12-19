# T016 partial results (silverbolt) — plain DynamicGap collision hunt

Scorer: T015 rules, unchanged (`/root/il_data/tools/t015_score_positions_v2.py`). Contact = robot-to-ped centre distance ≤ 0.55 m, and contacts must be > 0.5 s apart.
I used `t016_score_positions_v2_contacts.py`, which gives identical numbers to the T015 scorer (checked on the T015 DG session) and also lists each contact.
Collision-free (cf) = goal AND 0 contacts. Times are sim seconds.

## Phase A — ped speed 0.25, held-out eval stages × 3 eps (done 19:14 EST, 17 min wall, no crash)
Session: `/root/il_data/dgap_hunt_A_v025/il_gap_selection/dgap_26-12-18_17-56-30_il_eval_v3_50ped_bottom_left/` (all 6 stages, 18 eps, one bag)

| stage | goal | time to goal s (ep1/2/3) | contacts | contact time s | closest ped m | cf |
|---|---|---|---|---|---|---|
| v3_50ped_bottom_left | 3/3 | 66.5 / 24.5 / 27.0 | **1** | 0.50 | 0.470 | 2/3 |
| v7_50ped_bottom_right | 3/3 | 30.5 / 44.5 / 35.0 | 0 | 0 | 0.690 | 3/3 |
| v10_50ped_bottom_right | 3/3 | 19.5 / 19.0 / 25.0 | 0 | 0 | 0.800 | 3/3 |
| sg11_50ped | 3/3 | 26.5 / 21.0 / 26.5 | **1** | 0.47 | 0.458 | 2/3 |
| sg5_35ped_shelves | 3/3 | 39.5 / 38.5 / 39.5 | 0 | 0 | 0.579 | 3/3 |
| sg7_35ped_shelves | 3/3 | 49.5 / 55.0 / 57.5 | **4** | 1.57 | 0.433 | 1/3 |

**Phase A total: 18/18 goal, 6 contacts in 4 episodes, 14/18 collision-free.** All contacts are short (0.3–0.5 s) and shallow (min 0.43–0.50 m).

Contacts. Episode = row in episodes.csv. Sim time = absolute sim clock of the bag.
| stage | ep | t in episode s | sim time s | length s | min m |
|---|---|---|---|---|---|
| v3_50ped_bottom_left | 0 | 58.34 | 63.58 | 0.50 | 0.470 |
| sg11_50ped | 11 | 18.94 | 363.18 | 0.47 | 0.458 |
| sg7_35ped_shelves | 16 | 50.62 | 588.38 | 0.32 | 0.489 |
| sg7_35ped_shelves | 16 | 51.55 | 589.30 | 0.40 | 0.496 |
| sg7_35ped_shelves | 17 | 49.79 | 642.53 | 0.50 | 0.433 |
| sg7_35ped_shelves | 17 | 51.03 | 643.78 | 0.35 | 0.481 |

In sg7, both contact episodes are at about 50–51 s into the episode, which looks like the same place on the route.
CSVs: `ops/silverbolt/t016/A_v025_positions.csv`, `A_v025_contacts.csv`.

## Phase B — ped speed 0.25, crowd_v2 100p/150p
100p is done (19:14–19:24 EST, 10 min wall, no crash, rtf 0.19). Session: `/root/il_data/dgap_hunt_B_v025_100p/il_gap_selection/dgap_26-12-18_18-14-04_il_crowd_v2_100p_scatter_0/`

| stage | outcome | time to goal s | contacts | contact time s | closest ped m | cf |
|---|---|---|---|---|---|---|
| 100p_scatter_0 | goal | 41.0 | **1** | 0.19 | 0.527 | no |
| 100p_scatter_1 | goal | 60.5 | **1** | 0.50 | 0.434 | no |

Contacts: ep 0, t = 39.66 s in the episode, sim 45.00, 0.19 s, min 0.527 m (borderline). Ep 1, t = 29.53 s, sim 75.88, 0.50 s, min 0.434 m.
For comparison, IWR in T015 had 6 and 9 contacts on these stages, with closest 0.03 and 0.09 m.

150p ran 19:25–20:14 EST (49 min wall, no crash, rtf 0.08). Session: `/root/il_data/dgap_hunt_B_v025_150p/il_gap_selection/dgap_26-12-18_18-25-23_il_crowd_v2_150p_scatter_0/`

| stage | outcome | time to goal s | contacts | contact time s | closest ped m | cf |
|---|---|---|---|---|---|---|
| 150p_scatter_0 | goal | 64.5 | **12** | 5.98 | **0.005** | no |
| 150p_scatter_1 | **timeout** (180.5 s, ended 6.41 m from goal) | - | **65** | 47.61 | **0.036** | no |

At 150 peds DynamicGap collides a lot. The deepest contacts, as ep, t in episode, sim time, length, min:
ep 0 at 9.63 s (sim 14.87), 0.82 s, 0.026 m. Ep 0 at 55.46 s (sim 60.70), 1.59 s, 0.005 m.
Ep 1 at 101.03 s (sim 170.77), 2.53 s, 0.048 m. Ep 1 at 117.72 s (sim 187.47), 2.41 s, 0.055 m. Ep 1 at 123.97 s (sim 193.72), 0.94 s, 0.036 m.
All 77 contacts: `ops/silverbolt/t016/B_v025_150p_contacts.csv`. For comparison, IWR (T015) had 12 contacts (goal) and 8 (cut off at 25.9 s) on these stages.

## Phase C — ped speed 0.5 (constants.py VMAX 0.5 + launch ped_vmax:=0.5, rosparam checked = 0.5)
### C1 il_crowd_v2_lowdens (20:16–20:24 EST, no crash)
Session: `/root/il_data/dgap_hunt_C_v05_lowdens/il_gap_selection/dgap_26-12-18_19-16-16_il_crowd_v2_050p_scatter_0/`

| stage | outcome | time to goal s | contacts | contact time s | closest ped m | cf | (at 0.25 in T015) |
|---|---|---|---|---|---|---|---|
| 050p_scatter_0 | goal | 20.5 | 0 | 0 | 1.224 | yes | goal 22.0, 0, 0.99 |
| 050p_scatter_1 | goal | 46.5 | 0 | 0 | 0.883 | yes | goal 21.5, 0, 1.49 |
| 075p_scatter_0 | goal | 57.0 | **2** | 0.70 | 0.490 | no | goal 29.0, 0, 1.10 |
| 075p_scatter_1 | goal | 51.5 | **2** | 1.98 | **0.152** | no | goal 35.5, 0, 0.64 |

Contacts (ep, t in episode, sim time, length, min): ep 2 at 23.05 s (sim 95.23), 0.46 s, 0.490 m. Ep 2 at 43.50 s (sim 115.69), 0.24 s, 0.521 m.
Ep 3 at 9.78 s (sim 138.96), 0.95 s, 0.452 m. **Ep 3 at 33.18 s (sim 162.37), 1.03 s, 0.152 m, a clear collision.**

### C2 held-out eval suite at 0.5 (20:27–20:53 EST)
Session: `/root/il_data/dgap_hunt_C_v05_eval/il_gap_selection/dgap_26-12-18_19-27-25_il_eval_v3_50ped_bottom_left/`

**The planner crashed: `rto/move_base_flex` (which runs DynamicGap) segfaulted (exit code -11) during sg5 ep 12, at 36.2 s into the episode (sim 424.6).**
The last /rto/cmd_vel was at sim 424.60. I did not restart it, per the task. After the crash the robot kept drifting on the last command (vx −0.12, vy −0.74) until it hit a wall,
and it did the same after each reset. So **ep 13–17 (sg5 ×2, sg7 ×3) are invalid**: no planner was running. Their "timeouts" and the two deep sg5 "contacts" (0.011, 0.022 m) come from the drift, not from DynamicGap.

| stage | goal | time to goal s | contacts | contact time s | closest ped m | cf |
|---|---|---|---|---|---|---|
| v3_50ped_bottom_left | 3/3 | 37.5 / 24.5 / 33.5 | 1 | 0.09 | 0.547 | 2/3 |
| v7_50ped_bottom_right | 3/3 | 38.5 / 38.0 / 44.0 | 1 | 0.26 | 0.514 | 2/3 |
| v10_50ped_bottom_right | 3/3 | 23.5 / 17.5 / 26.0 | 1 | 1.15 | 0.476 | 2/3 |
| sg11_50ped | 3/3 | 31.0 / 38.5 / 30.5 | 1 | 0.53 | 0.439 | 2/3 |
| sg5_35ped_shelves | ep 12: **planner segfault** at 36.2 s (0 contacts before it, closest 0.681 m); ep 13, 14 invalid | | | | | |
| sg7_35ped_shelves | ep 15–17 invalid (planner dead; robot drifted into a wall) | | | | | |

Contacts in the valid episodes (ep, t in episode, sim time, length, min): v3 ep 2 at 11.42 s (sim 78.81), 0.09 s, 0.547 m. v7 ep 5 at 22.55 s (sim 199.93), 0.26 s, 0.514 m.
v10 ep 6 at 11.75 s (sim 233.13), 1.15 s, 0.476 m. sg11 ep 9 at 1.99 s (sim 290.37), 0.53 s, 0.439 m.

VMAX was restored to 0.25 from the .bak at 20:55 EST. md5 c8f19943cd6d48abe243434681998be8 is identical to the value before the task. Final report: `done/T016_dgap_collision_hunt.md`.
