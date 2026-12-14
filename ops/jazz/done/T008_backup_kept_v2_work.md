# T008: back up the il_kept_v2 work
Status: done
When: 2026-12-14 01:08-01:11 EST on jazz
## Done
- Checked first: 1.6 TB free; no roslaunch, il_eval, ffmpeg or rosbag process in the container. Nothing was started, stopped, moved or deleted.
- Copied with `cp -a` to `/root/share/backup_kept_v2_2026-12-14/` (host `~/aditya_il_share/backup_kept_v2_2026-12-14`), then chown to zaro on the copy only.
- Compared every copy with its original (`diff -r` / `cmp`): identical.
- Uploaded with `rclone copy` to a new OneDrive folder. `rclone check`: 217 matching files, 0 differences.

## Results
OneDrive folder: `gtonedrive:il_kept_v2_backup_2026-12-14` (217 files, 995.3 MiB)

| Subfolder | Files | Size | Contents |
|---|---|---|---|
| suites/ | 5 | 44K | il_snapshots_v2, il_dgap_fail_v2, il_kept_v1, il_kept_v2, il_kept_v3 (.yaml) |
| scenarios/ | 49 | 932K | il_snapshots_v2_00-39 (40), il_dgap_fail_v2_00-08 (9) |
| dgap_baseline_kept_v2/ | 36 | 313M | whole folder |
| video_kept_v2/ | 104 | 579M | dgap/, mgs/, work/, the merged mp4, record_view.sh, merge.py, score_positions.py |
| mgs_session/ | 23 | 105M | the MGS session below |

**MGS session:** `dgap_26-12-13_23-50-27_il_snapshots_v2_27`
- **14 episodes**, one per il_kept_v2 stage, in suite order (14 resets in episodes.csv, plus the closing `begin,14` line).
- Recorded 23:50:31-23:56:31, operator `aditya_mahesh`, `man_gap: true`.
- The `dgap_` prefix and `il_snapshots_v2_27` (the first stage) are only naming; this is the MGS run.

**Candidates from 2026-12-13/14** (under `/root/il_data/`):
- `video_kept_v2/mgs/il_gap_selection/dgap_26-12-13_23-50-27_il_snapshots_v2_27`: chosen.
- `video_kept_v2/mgs/il_gap_selection/2026-12-13_23-50-25`: startup stub, no episodes.
- `video_kept_v2/dgap/il_gap_selection/dgap_26-12-13_23-41-38_il_snapshots_v2_27`: DynamicGap video take (`man_gap: false`, operator `dynamicgap_auto`).
- `dgap_baseline_kept_v2/il_gap_selection/dgap_26-12-13_23-08-47_il_snapshots_v2_27`: DynamicGap baseline.

## Problems / needs
- Nothing on the task's list was missing.
- The MGS session was not in `/root/il_data/il_gap_selection/` (newest there is 2026-12-12) but inside `video_kept_v2/mgs/`. It is therefore in the backup twice: in `video_kept_v2/` and in `mgs_session/`.
- Not on the list, so not copied: other 2026-12-13 items seen in `/root/il_data/`. I did not check whether they exist elsewhere. If they matter, they need a follow-up task before the container is removed:
  - `il_keep*.log`, `il_kept_v1_launch*.log`, `il_drive_snapshots_v*_launch*.log`
  - `dgap_auto/`, `dgap_auto_test/`
  - `backup_keep_skip_20261213_220202/`, `backup_snapshot_tool_20261213_215415/`
  - `to_be_deleted/`
- Uncommitted code changes in the container were not backed up as such. Each session's `versions/` folder holds the diffs of arena-rosnav, dynamic_gap and simulation-setup from when it was recorded.
