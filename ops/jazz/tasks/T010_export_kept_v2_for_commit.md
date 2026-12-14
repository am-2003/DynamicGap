# T010: copy the il_kept_v2 suites, scenarios and scripts into the ops repo (copy only)

Aditya approved committing these to the snapshot_tool branch; the orchestrator commits them from the
ops repo. Copy only: start, stop, move or delete nothing. A campaign may be running; do not touch it.

Copy from `~/aditya_il_share/backup_kept_v2_2026-12-14/` (the T008 backup) into
`~/ops_dynamicgap/ops/jazz/export_kept_v2/`:
- `suites/` (5 yaml) and `scenarios/` (49 json), as they are
- `scripts/`: record_view.sh, merge.py, score_positions.py from video_kept_v2/, plus any other script
  used to build, score or record the kept suites that you find in /root/il_data/video_kept_v2/work or
  /root/il_data/dgap_baseline_kept_v2 (text files under 200 KB only; no videos, bags or csv data)
- the keep lists from `~/aditya_il_share/snapshots/` (the Y/N lists for kept_v1/v2/v3, text only)
Add `export_kept_v2/README.md`: one line per file, what it is and its source path; then the paths
inside the container that the suites expect for the scenario JSONs.
Grep everything copied for secrets (tokens, rclone config, passwords, `~/.ssh`); leave out any hit and say so.
Report: file list with sizes, total size (must be under 5 MB), anything left out.
