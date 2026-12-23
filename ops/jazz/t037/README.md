# Ewan-replication DynamicGap run (jazz, 2026-12-22, ops tasks T035/T036)

Planner: DynamicGap only (dynamic_gap branch `mgs_bc`). Settings: ped vmax 0.25, `projection_operator: false`, `holonomic: true`.
Pedsim has the T029 patch, so force factor 0 really is 0. That makes the peds non-compliant: they don't dodge the robot.

Environments (suite `ewan_replicate_1222.yaml`, 5 episodes per stage, timeout 180 s):
- Ewan's 50ped_daniel: `gru_learn/scenarios/0_50ped_middle_start_v2..v11.json`. These are today's files, after the
  2026-07-12 "robot doesnt spawn on top of people" change, not Ewan's June versions.
- airport_lanes 1-5: `map_empty/scenarios/airport_49.json` (standing in for `_1`) and `airport_49_2..5.json`. `_1` and `_6..10` exist nowhere.

## Result on 50ped_daniel
- 5/50 episodes had contact (ped centre <= 0.55 m from the robot), and all 5 were on v6.
- 50/50 episodes reached the goal.
- For comparison, Ewan's June numbers were 29.6% (ff 0.3) and 37.6% ("0.0", which was really 0.3 on that pedsim).
- `metrics_positions.csv` scores only the 50 daniel episodes. The 25 airport_lanes episodes are in the bags but unscored.

## Contents
- `ewan_replicate_1222/`: sessions, bags and `metrics_positions.csv`.
  - `il_gap_selection/2026-12-22_20-36-11/` is the empty launch from before the relaunch.
- `ewan_replicate_1222_launch.log`: the launch log.
- `ewan_replicate_1222.yaml`: the benchmark suite.
- `t036_scoring_ewan_daniel_1222/`: T036's scoring outputs. **These belong to a different run**: `gru_learn/scenarios/0..9.json`
  (15 peds each), 50 episodes. That run had 14/50 collision episodes (28%) and 36/50 goals. Its raw data is not included here.
