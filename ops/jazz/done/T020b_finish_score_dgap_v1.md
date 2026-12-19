# T020b: finish scoring the DynamicGap run on il_crowd_v1
Status: done
When: 2026-12-18 ~19:10 on jazz

## Done
- Checked for running processes: nothing running (no roslaunch, il_eval or score_positions). I did not start or stop any sim.
- `/root/il_data/dgap_crowd_v1/metrics_positions.csv` exists: 16 rows, one per episode 0–15, written 16:38.
  The last bag (session_2.bag) closed at 15:45. `score_positions.py` writes the CSV only once, after all episodes are scored,
  so the output is complete. **I did not re-run the scorer.**
- The CSV has no wall/sim time for the last episode (15), because the script measures each episode from its reset to the next one.
  I worked it out by hand from `episodes.csv`, using reset 15 → the final `begin,16` row:
  wall 1995.8 s, sim 159.0 s.

## Results (T017: plain DynamicGap, il_crowd_v1, 16 stages, Pedsim VMAX 0.25)
Contact = robot–ped centre distance ≤ 0.55 m; separate contacts need a gap of more than 0.5 s. CF = reached the goal with no contact.

| ep | stage | peds (in sim) | outcome | time s | contacts | contact s | closest ped m | CF | sim/wall |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 050p_cross | 50 (50) | GOAL | 58.0 | 1 | 0.20 | 0.541 | no | 0.56 |
| 1 | 050p_oncoming | 50 (50) | GOAL | 30.0 | 0 | 0 | 1.375 | **yes** | 0.56 |
| 2 | 050p_cluster | 50 (50) | GOAL | 39.0 | 1 | 0.38 | 0.529 | no | 0.55 |
| 3 | 050p_mixed | 50 (50) | GOAL | 31.0 | 0 | 0 | 0.667 | **yes** | 0.55 |
| 4 | 075p_cross | 75 (75) | GOAL | 103.5 | 1 | 1.33 | 0.295 | no | 0.29 |
| 5 | 075p_oncoming | 75 (75) | GOAL | 27.0 | 0 | 0 | 0.655 | **yes** | 0.29 |
| 6 | 075p_cluster | 75 (75) | GOAL | 45.0 | 1 | 0.20 | 0.540 | no | 0.29 |
| 7 | 075p_mixed | 75 (75) | GOAL | 54.0 | 2 | 1.47 | 0.118 | no | 0.28 |
| 8 | 100p_cluster | 100 (83) | GOAL | 80.5 | 2 | 2.74 | 0.417 | no | 0.23 |
| 9 | 100p_oncoming | 100 (99) | GOAL | 85.5 | 6 | 4.04 | 0.271 | no | 0.18 |
| 10 | 100p_cross | 100 (100) | GOAL | 138.5 | 12 | 7.50 | 0.028 | no | 0.18 |
| 11 | 100p_mixed | 100 (100) | GOAL | 104.5 | 10 | 7.54 | 0.160 | no | 0.17 |
| 12 | 150p_cluster | 150 (126) | GOAL | 67.0 | 10 | 4.52 | 0.272 | no | 0.11 |
| 13 | 150p_oncoming | 150 (135) | GOAL | 126.0 | 26 | 12.63 | 0.083 | no | 0.10 |
| 14 | 150p_cross | 150 (150) | TIMEOUT (12.6 m from goal) | 180.5 | 27 | 14.83 | 0.050 | no | 0.08 |
| 15 | 150p_mixed | 150 (150) | GOAL | 159.0 | 36 | 18.69 | 0.110 | no | 0.08 (by hand) |

Per ped count (sim/wall = total sim s ÷ total wall s):

| peds | goals | collision-free | sim s / wall s | total wall time |
|---|---|---|---|---|
| 50 | 4/4 | 2/4 | 158.0 / 283.8 = **0.56** | 4.7 min |
| 75 | 4/4 | 1/4 | 229.5 / 800.2 = **0.29** | 13.3 min |
| 100 | 4/4 | 0/4 | 409.0 / 2200.1 = **0.19** | 36.7 min |
| 150 | 3/4 | 0/4 | 532.5 / 6086.3 = **0.09** | 101.4 min |
| all | 15/16 | 3/16 | | |

- Full CSV, including min scan, cmd gap, stuck peds and spawn checks: `/root/il_data/dgap_crowd_v1/metrics_positions.csv`
- Bags: `/root/il_data/dgap_crowd_v1/il_gap_selection/dgap_26-12-18_13-08-54_il_crowd_v1_050p_cross_0/session_{0,1,2}.bag` (5.7 GB)

## Problems / needs
- Some stages had fewer peds than requested: 100p_cluster 83, 100p_oncoming 99, 150p_cluster 126, 150p_oncoming 135.
  The cluster and oncoming layouts seem to lose some spawns at high counts.
- Peds spawned closer than 0.4 m apart (pairs per stage): 150p_mixed 69, 100p_mixed 13, 150p_cross 12, 075p_mixed 10, 050p_mixed 7.
  Mixed layouts are hit worst, so the generator's spacing should be checked.
- Some peds never moved (stuck: start and end < 0.5 m apart), up to 17 in 150p_cross.
- Sim speed falls roughly with ped count: 0.56× at 50 peds, 0.09× at 150 peds.
