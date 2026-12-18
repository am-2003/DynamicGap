# T015: QUICK DynamicGap on il_crowd_v2 50/75 peds + same scoring for IWR
Status: done
When: 2026-12-18 18:33–18:45 EST on silverbolt (container clock CST)

## Done
- Checked first that nothing was running: campaign status said "nothing running", and pgrep found no roslaunch, il_eval, rviz or rosmaster.
- Made the sub-suite `il_crowd_v2_lowdens.yaml` in `arena_bringup/configs/benchmark/suites/`. It holds the 4 stage blocks
  (050p_scatter_0/1, 075p_scatter_0/1) copied byte-for-byte from il_crowd_v2.yaml, plus a header comment. It loads with the 4 stages.
- Ran plain DynamicGap detached, with the same launch as jazz's T017:
  `roslaunch arena_bringup start_trials.launch tm_modules:=benchmark benchmark_suite:=il_crowd_v2_lowdens.yaml ped_vmax:=0.25 record_il:=true il_data_root:=/root/il_data/dgap_crowd_v2_lowdens il_operator:=dynamicgap_auto`.
  The log is `/root/il_data/il_crowd_v2_lowdens_dgap_launch.log`. It ran 17:35:49–17:40:35 CST, which is **under 5 min wall**. All 4 stages completed, then the launch
  shut down by itself. The "REQUIRED process [master] has died" and XmlRpc lines in the log come from the benchmark module's normal relaunch for each stage, the same as on jazz. Nothing crashed.
  The session (110 MB) is `/root/il_data/dgap_crowd_v2_lowdens/il_gap_selection/dgap_26-12-18_17-35-46_il_crowd_v2_050p_scatter_0/`.
- Scorer: `ops/silverbolt/t015/score_positions_v2.py` (in the container at `/root/il_data/tools/t015_score_positions_v2.py`).
  It is jazz's `score_positions.py` with the same rules: contact means robot-to-ped centre distance ≤ 0.55 m, and contacts must be separated by more than 0.5 s; GOAL means the robot ends ≤ 1.1 m from the goal; TIMEOUT means the episode ran ≥ timeout−0.6 s.
  It reads only `/rto/odom`, `/pedsim_simulator/pedsim_agents_data` and episodes.csv. I removed scan, cmd_vel, the spawn checks and the hard-coded path.
  It took 24 s on the DynamicGap bag and about 6 min on IWR's 1.4 GB bag.
- Scored IWR's T014 v2 session (`/root/il_data/iwr_crowd_v2/hg_iwr_r14/sessions/il_gap_selection/dgap_26-12-18_14-30-54_.../`)
  with the same script, for **all 8** v2 stages.
- Outputs: `/root/il_data/dgap_crowd_v2_lowdens/metrics_positions_t015.csv` and `/root/il_data/iwr_crowd_v2/metrics_positions_t015.csv`.
  Copies are in `ops/silverbolt/t015/`. Nothing is left running.

## Results
Same scorer for both. Contacts use the 0.55 m centre-distance rule. Time is the time to goal in sim seconds. Closest is the minimum robot-to-ped centre distance. Collision-free means goal AND 0 contacts.

| stage | DG outcome | DG time s | DG contacts (time s) | DG closest m | DG coll-free | IWR outcome | IWR time s | IWR contacts (time s) | IWR closest m | IWR coll-free |
|---|---|---|---|---|---|---|---|---|---|---|
| 050p_scatter_0 | goal | 22.0 | 0 (0) | 0.99 | **yes** | goal | 44.5 | 1 (0.29) | 0.53 | no |
| 050p_scatter_1 | goal | 21.5 | 0 (0) | 1.49 | **yes** | goal | 34.5 | 2 (3.64) | 0.24 | no |
| 075p_scatter_0 | goal | 29.0 | 0 (0) | 1.10 | **yes** | goal | 28.5 | 3 (3.24) | 0.37 | no |
| 075p_scatter_1 | goal | 35.5 | 0 (0) | 0.64 | **yes** | goal | 44.5 | 5 (7.41) | 0.14 | no |
| 100p_scatter_0 | not run | | | | | goal | 53.0 | 6 (6.59) | 0.03 | no |
| 100p_scatter_1 | not run | | | | | goal | 57.5 | 9 (7.33) | 0.09 | no |
| 150p_scatter_0 | not run | | | | | goal | 41.0 | 12 (9.03) | 0.05 | no |
| 150p_scatter_1 | not run | | | | | cut off (T014 wall limit) at 25.9 s | - | 8 (8.46) | 0.02 | no |

- **50/75 peds: DynamicGap 4/4 collision-free, with 0 contacts and no ped closer than 0.64 m. IWR 0/4 collision-free, with 11 contacts and closest 0.14 m.**
  Both reach the goal 4/4. DynamicGap was faster or equal on every stage: 22 vs 44.5, 21.5 vs 34.5, 29 vs 28.5, 35.5 vs 44.5 s.
- All 8 v2 stages for IWR: 7/8 goal, 0/8 collision-free, 46 contacts.
- None of the crashes listed above happened (the sim does not stop on contact, and no stage died).
- Sim speed (sim s per wall s, from episodes.csv): DynamicGap 50p 0.61 and 0.59, 75p 0.31 and 0.31. IWR (T014) 50p 0.59 and 0.60, 75p 0.31 and 0.31,
  100p 0.18, 150p 0.08. The two methods run at the same speed at the same ped count.
- ped_vmax 0.25 was passed on the launch line; `Pedsim.VMAX = lp("VMAX", 0.25)` is still at constants.py:214.

## Problems / needs
- With this 0.55 m rule, IWR's v2 contact counts differ from T014's planner-STATUS_COLLIDING counts (for example 075p_scatter_1: 5 here vs 9 in T014). For any comparison with DynamicGap, use the numbers here.
  IWR's only contact on 050p_scatter_0 is borderline: one 0.29 s run at a minimum of 0.528 m.
- DynamicGap was not run at 100/150 peds (out of scope). At silverbolt speed that would take about 15 min wall for 100p and about 25–50 min for 150p.
- Harmless warning while reading the bags: "Characters replaced when decoding message pedsim_msgs/PedsimAgentsDataframe ... 0xff". It comes from a string field of the message, not from the positions.
- The last DynamicGap stage's rtf was computed by hand from the final `begin` row (35.5 s sim / 114.3 s wall). The script only uses reset-to-reset times.
