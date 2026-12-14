# il_kept_v2 export (T010, 2026-12-14, jazz)

Copies, unchanged, of the snapshot suites, their scenarios, and the scripts and keep lists behind them.
`BK` = `~/aditya_il_share/backup_kept_v2_2026-12-14/` (the T008 backup), `IL` = `/root/il_data/` in the container `il_aditya`, `SNAP` = `~/aditya_il_share/snapshots/`.
The suites and scenarios also matched the live container files (md5) when exported.

## Suites (source: `BK/suites/`)

- `suites/il_snapshots_v2.yaml`: 40 episodes from the manual snapshots (made by il_tools/il_snapshot_suite). Source `BK/suites/il_snapshots_v2.yaml`
- `suites/il_dgap_fail_v2.yaml`: 9 episodes from snapshots of DynamicGap failures (made by il_tools/il_snapshot_suite). Source `BK/suites/il_dgap_fail_v2.yaml`
- `suites/il_kept_v1.yaml`: 22 stages kept in round 1. Source `BK/suites/il_kept_v1.yaml`
- `suites/il_kept_v2.yaml`: 14 stages kept in round 2. Source `BK/suites/il_kept_v2.yaml`
- `suites/il_kept_v3.yaml`: 21 stages: the 12 manual snapshots of il_kept_v2 + all 9 of il_dgap_fail_v2. Source `BK/suites/il_kept_v3.yaml`

## Scripts

- `scripts/video_kept_v2/record_view.sh`: records display :95 with ffmpeg during one benchmark run. Source `BK/video_kept_v2/record_view.sh` (= `IL/video_kept_v2/record_view.sh`)
- `scripts/video_kept_v2/merge.py`: builds the side-by-side DynamicGap vs MGS video of the 14 il_kept_v2 scenarios (log end times and paths are hard-coded for that run). Source `BK/video_kept_v2/merge.py` (= `IL/video_kept_v2/merge.py`)
- `scripts/video_kept_v2/score_positions.py`: scores a run from robot/pedestrian positions in the bags; run folder is the argument; writes metrics_positions.csv. Source `BK/video_kept_v2/score_positions.py` (= `IL/video_kept_v2/score_positions.py`)
- `scripts/dgap_baseline_kept_v2/score.py`: scores the DynamicGap baseline with il_eval.episode_metrics; writes metrics.csv. Source `BK/dgap_baseline_kept_v2/score.py` (= `IL/dgap_baseline_kept_v2/score.py`)
- `scripts/dgap_baseline_kept_v2/score_positions.py`: the same position scorer, with the baseline folder hard-coded. Source `BK/dgap_baseline_kept_v2/score_positions.py` (= `IL/dgap_baseline_kept_v2/score_positions.py`)

The scoring scripts import `il_bags` / `il_eval` from `/root/arena_ws/src/planners/dynamic_gap/il_tools`.

## Keep lists (stages kept, one name per line; skipped stages are not listed)

- `keep_lists/keep_round1_il_drive_snapshots_v2.txt`: 22 kept from il_drive_snapshots_v2; same stages and order as il_kept_v1. Source `SNAP/keep_round1_il_drive_snapshots_v2.txt`
- `keep_lists/keep_round2_il_kept_v1.txt`: 14 kept from il_kept_v1; same stages and order as il_kept_v2. Source `SNAP/keep_round2_il_kept_v1.txt`

There is no list for il_kept_v3 in `SNAP`; its header comment says how it was composed.

## Scenarios (source: `BK/scenarios/`, same file name)

Each line: snapshot it was made from; the snapshot's note; its original scenario; kept suites that use it.

- `scenarios/il_dgap_fail_v2_00.json`: from `snap_0_50ped_middle_start_v4_20261213-170258.json`; in_crowd at 13.2 s (min dist 1.71 m); 0_50ped_middle_start_v4.json; il_kept_v3. Source `BK/scenarios/il_dgap_fail_v2_00.json`
- `scenarios/il_dgap_fail_v2_01.json`: from `snap_0_50ped_middle_start_v4_20261213-170314.json`; in_crowd at 8.3 s (min dist 1.13 m); 0_50ped_middle_start_v4.json; il_kept_v3. Source `BK/scenarios/il_dgap_fail_v2_01.json`
- `scenarios/il_dgap_fail_v2_02.json`: from `snap_0_50ped_middle_start_v4_20261213-170342.json`; in_crowd at 14.1 s (min dist 1.41 m); 0_50ped_middle_start_v4.json; il_kept_v3. Source `BK/scenarios/il_dgap_fail_v2_02.json`
- `scenarios/il_dgap_fail_v2_03.json`: from `snap_0_50ped_middle_start_v4_20261213-170412.json`; in_crowd at 10.7 s (min dist 1.84 m); 0_50ped_middle_start_v4.json; il_kept_v3. Source `BK/scenarios/il_dgap_fail_v2_03.json`
- `scenarios/il_dgap_fail_v2_04.json`: from `snap_0_50ped_middle_start_v6_20261213-170128.json`; contact at 21.6 s (min dist 0.43 m); 0_50ped_middle_start_v6.json; il_kept_v1, il_kept_v2, il_kept_v3. Source `BK/scenarios/il_dgap_fail_v2_04.json`
- `scenarios/il_dgap_fail_v2_05.json`: from `snap_0_50ped_middle_start_v6_20261213-170446.json`; in_crowd at 4.9 s (min dist 1.31 m); 0_50ped_middle_start_v6.json; il_kept_v1, il_kept_v3. Source `BK/scenarios/il_dgap_fail_v2_05.json`
- `scenarios/il_dgap_fail_v2_06.json`: from `snap_0_50ped_middle_start_v6_20261213-170525.json`; in_crowd at 6.9 s (min dist 0.71 m); 0_50ped_middle_start_v6.json; il_kept_v1, il_kept_v2, il_kept_v3. Source `BK/scenarios/il_dgap_fail_v2_06.json`
- `scenarios/il_dgap_fail_v2_07.json`: from `snap_0_50ped_middle_start_v8_20261213-170608.json`; in_crowd at 2.3 s (min dist 1.0 m); 0_50ped_middle_start_v8.json; il_kept_v3. Source `BK/scenarios/il_dgap_fail_v2_07.json`
- `scenarios/il_dgap_fail_v2_08.json`: from `snap_0_50ped_middle_start_v8_20261213-170653.json`; in_crowd at 5.5 s (min dist 1.22 m); 0_50ped_middle_start_v8.json; il_kept_v3. Source `BK/scenarios/il_dgap_fail_v2_08.json`
- `scenarios/il_snapshots_v2_00.json`: from `snap_0_50ped_middle_start_v2_20261212-151657.json`; service; 0_50ped_middle_start_v2.json; il_kept_v1. Source `BK/scenarios/il_snapshots_v2_00.json`
- `scenarios/il_snapshots_v2_01.json`: from `snap_0_50ped_middle_start_v2_20261212-151735.json`; service; 0_50ped_middle_start_v2.json; not kept. Source `BK/scenarios/il_snapshots_v2_01.json`
- `scenarios/il_snapshots_v2_02.json`: from `snap_0_50ped_middle_start_v2_20261212-151821.json`; service; 0_50ped_middle_start_v2.json; il_kept_v1. Source `BK/scenarios/il_snapshots_v2_02.json`
- `scenarios/il_snapshots_v2_03.json`: from `snap_0_50ped_middle_start_v2_20261212-151904.json`; service; 0_50ped_middle_start_v2.json; not kept. Source `BK/scenarios/il_snapshots_v2_03.json`
- `scenarios/il_snapshots_v2_04.json`: from `snap_0_50ped_middle_start_v2_20261212-151913.json`; service; 0_50ped_middle_start_v2.json; not kept. Source `BK/scenarios/il_snapshots_v2_04.json`
- `scenarios/il_snapshots_v2_05.json`: from `snap_0_50ped_middle_start_v2_20261212-151930.json`; service; 0_50ped_middle_start_v2.json; not kept. Source `BK/scenarios/il_snapshots_v2_05.json`
- `scenarios/il_snapshots_v2_06.json`: from `snap_0_50ped_middle_start_v4_20261212-152012.json`; service; 0_50ped_middle_start_v4.json; il_kept_v1. Source `BK/scenarios/il_snapshots_v2_06.json`
- `scenarios/il_snapshots_v2_07.json`: from `snap_0_50ped_middle_start_v4_20261212-152017.json`; service; 0_50ped_middle_start_v4.json; il_kept_v1. Source `BK/scenarios/il_snapshots_v2_07.json`
- `scenarios/il_snapshots_v2_08.json`: from `snap_0_50ped_middle_start_v4_20261212-152026.json`; service; 0_50ped_middle_start_v4.json; not kept. Source `BK/scenarios/il_snapshots_v2_08.json`
- `scenarios/il_snapshots_v2_09.json`: from `snap_0_50ped_middle_start_v4_20261212-152059.json`; service; 0_50ped_middle_start_v4.json; il_kept_v1, il_kept_v2, il_kept_v3. Source `BK/scenarios/il_snapshots_v2_09.json`
- `scenarios/il_snapshots_v2_10.json`: from `snap_0_50ped_middle_start_v4_20261212-152319.json`; service; 0_50ped_middle_start_v4.json; not kept. Source `BK/scenarios/il_snapshots_v2_10.json`
- `scenarios/il_snapshots_v2_11.json`: from `snap_0_50ped_middle_start_v4_20261212-152350.json`; service; 0_50ped_middle_start_v4.json; not kept. Source `BK/scenarios/il_snapshots_v2_11.json`
- `scenarios/il_snapshots_v2_12.json`: from `snap_0_50ped_middle_start_v6_20261212-152429.json`; service; 0_50ped_middle_start_v6.json; il_kept_v1, il_kept_v2, il_kept_v3. Source `BK/scenarios/il_snapshots_v2_12.json`
- `scenarios/il_snapshots_v2_13.json`: from `snap_0_50ped_middle_start_v6_20261212-152432.json`; service; 0_50ped_middle_start_v6.json; il_kept_v1, il_kept_v2, il_kept_v3. Source `BK/scenarios/il_snapshots_v2_13.json`
- `scenarios/il_snapshots_v2_14.json`: from `snap_0_50ped_middle_start_v6_20261212-152442.json`; service; 0_50ped_middle_start_v6.json; not kept. Source `BK/scenarios/il_snapshots_v2_14.json`
- `scenarios/il_snapshots_v2_15.json`: from `snap_0_50ped_middle_start_v6_20261212-152517.json`; service; 0_50ped_middle_start_v6.json; il_kept_v1, il_kept_v2, il_kept_v3. Source `BK/scenarios/il_snapshots_v2_15.json`
- `scenarios/il_snapshots_v2_16.json`: from `snap_0_50ped_middle_start_v6_20261212-152523.json`; service; 0_50ped_middle_start_v6.json; not kept. Source `BK/scenarios/il_snapshots_v2_16.json`
- `scenarios/il_snapshots_v2_17.json`: from `snap_0_50ped_middle_start_v6_20261212-152555.json`; service; 0_50ped_middle_start_v6.json; il_kept_v1. Source `BK/scenarios/il_snapshots_v2_17.json`
- `scenarios/il_snapshots_v2_18.json`: from `snap_0_50ped_middle_start_v6_20261212-152557.json`; service; 0_50ped_middle_start_v6.json; not kept. Source `BK/scenarios/il_snapshots_v2_18.json`
- `scenarios/il_snapshots_v2_19.json`: from `snap_0_50ped_middle_start_v6_20261212-152600.json`; service; 0_50ped_middle_start_v6.json; not kept. Source `BK/scenarios/il_snapshots_v2_19.json`
- `scenarios/il_snapshots_v2_20.json`: from `snap_0_50ped_middle_start_v6_20261212-152632.json`; service; 0_50ped_middle_start_v6.json; il_kept_v1, il_kept_v2, il_kept_v3. Source `BK/scenarios/il_snapshots_v2_20.json`
- `scenarios/il_snapshots_v2_21.json`: from `snap_0_50ped_middle_start_v6_20261212-152714.json`; service; 0_50ped_middle_start_v6.json; not kept. Source `BK/scenarios/il_snapshots_v2_21.json`
- `scenarios/il_snapshots_v2_22.json`: from `snap_0_50ped_middle_start_v8_20261212-152749.json`; service; 0_50ped_middle_start_v8.json; il_kept_v1, il_kept_v2, il_kept_v3. Source `BK/scenarios/il_snapshots_v2_22.json`
- `scenarios/il_snapshots_v2_23.json`: from `snap_0_50ped_middle_start_v8_20261212-152838.json`; service; 0_50ped_middle_start_v8.json; not kept. Source `BK/scenarios/il_snapshots_v2_23.json`
- `scenarios/il_snapshots_v2_24.json`: from `snap_0_50ped_middle_start_v8_20261212-152847.json`; service; 0_50ped_middle_start_v8.json; not kept. Source `BK/scenarios/il_snapshots_v2_24.json`
- `scenarios/il_snapshots_v2_25.json`: from `snap_0_50ped_middle_start_v8_20261212-153000.json`; service; 0_50ped_middle_start_v8.json; not kept. Source `BK/scenarios/il_snapshots_v2_25.json`
- `scenarios/il_snapshots_v2_26.json`: from `snap_0_50ped_middle_start_v8_20261212-153009.json`; service; 0_50ped_middle_start_v8.json; not kept. Source `BK/scenarios/il_snapshots_v2_26.json`
- `scenarios/il_snapshots_v2_27.json`: from `snap_smartgap_scenario6_20261212-151253.json`; service; smartgap_scenario6.json; il_kept_v1, il_kept_v2, il_kept_v3. Source `BK/scenarios/il_snapshots_v2_27.json`
- `scenarios/il_snapshots_v2_28.json`: from `snap_smartgap_scenario6_20261212-151322.json`; service; smartgap_scenario6.json; il_kept_v1, il_kept_v2, il_kept_v3. Source `BK/scenarios/il_snapshots_v2_28.json`
- `scenarios/il_snapshots_v2_29.json`: from `snap_smartgap_scenario6_20261212-151330.json`; service; smartgap_scenario6.json; il_kept_v1, il_kept_v2, il_kept_v3. Source `BK/scenarios/il_snapshots_v2_29.json`
- `scenarios/il_snapshots_v2_30.json`: from `snap_smartgap_scenario6_20261212-151334.json`; service; smartgap_scenario6.json; il_kept_v1. Source `BK/scenarios/il_snapshots_v2_30.json`
- `scenarios/il_snapshots_v2_31.json`: from `snap_smartgap_scenario6_20261212-151338.json`; service; smartgap_scenario6.json; il_kept_v1, il_kept_v2, il_kept_v3. Source `BK/scenarios/il_snapshots_v2_31.json`
- `scenarios/il_snapshots_v2_32.json`: from `snap_smartgap_scenario6_20261212-151351.json`; service; smartgap_scenario6.json; il_kept_v1, il_kept_v2, il_kept_v3. Source `BK/scenarios/il_snapshots_v2_32.json`
- `scenarios/il_snapshots_v2_33.json`: from `snap_smartgap_scenario6_20261212-151417.json`; service; smartgap_scenario6.json; not kept. Source `BK/scenarios/il_snapshots_v2_33.json`
- `scenarios/il_snapshots_v2_34.json`: from `snap_smartgap_scenario8_20261212-151431.json`; service; smartgap_scenario8.json; il_kept_v1, il_kept_v2, il_kept_v3. Source `BK/scenarios/il_snapshots_v2_34.json`
- `scenarios/il_snapshots_v2_35.json`: from `snap_smartgap_scenario8_20261212-151438.json`; service; smartgap_scenario8.json; il_kept_v1. Source `BK/scenarios/il_snapshots_v2_35.json`
- `scenarios/il_snapshots_v2_36.json`: from `snap_smartgap_scenario8_20261212-151523.json`; service; smartgap_scenario8.json; not kept. Source `BK/scenarios/il_snapshots_v2_36.json`
- `scenarios/il_snapshots_v2_37.json`: from `snap_smartgap_scenario8_20261212-151532.json`; service; smartgap_scenario8.json; not kept. Source `BK/scenarios/il_snapshots_v2_37.json`
- `scenarios/il_snapshots_v2_38.json`: from `snap_smartgap_scenario8_20261212-151612.json`; service; smartgap_scenario8.json; not kept. Source `BK/scenarios/il_snapshots_v2_38.json`
- `scenarios/il_snapshots_v2_39.json`: from `snap_smartgap_scenario8_20261212-151623.json`; service; smartgap_scenario8.json; not kept. Source `BK/scenarios/il_snapshots_v2_39.json`

## Where the container expects them

The suites name each scenario by file name only (`config: SCENARIO: file:`), with `map: gru_learn`. The task generator looks them up in the map's world folder, so put:

- scenario JSONs in `/root/arena_ws/src/arena/simulation-setup/worlds/gru_learn/scenarios/`
- suites in `/root/arena_ws/src/arena/arena-rosnav/arena_bringup/configs/benchmark/suites/`
