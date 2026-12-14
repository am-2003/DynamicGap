# T008: back up the il_kept_v2 work (copy only; no simulation)

Aditya's first draft of the training environment (handoff 2026-12-14) has files that exist only inside
the container. Copy them out, so removing the container cannot lose them. Do not start, stop or restart
anything (he may be screen recording); copying is all. Never delete or move originals.

1. Check what exists (inside the container): /root/il_data/dgap_baseline_kept_v2/, /root/il_data/video_kept_v2/
   (incl. dgap/, mgs/ and the scripts one level up: record_view.sh, merge.py, score_positions.py), the suite
   files il_snapshots_v2.yaml, il_dgap_fail_v2.yaml, il_kept_v1.yaml, il_kept_v2.yaml, il_kept_v3.yaml
   (arena_bringup/configs/benchmark/suites/) and their scenario JSONs
   (simulation-setup/worlds/gru_learn/scenarios/il_snapshots_v2_*.json, il_dgap_fail_v2_*.json), and the
   MGS session recorded with record_il during the video take (find it under /root/il_data/il_gap_selection/,
   newest sessions of 2026-12-13/14; list candidates and pick the one whose stages are il_kept_v2).
2. Copy (cp -a, inside the container) to /root/share/backup_kept_v2_2026-12-14/ with subfolders
   suites/, scenarios/, dgap_baseline_kept_v2/, video_kept_v2/, mgs_session/<name>/. Then
   `docker exec il_aditya chown -R $(id -u):$(id -g) /root/share/backup_kept_v2_2026-12-14` from the host.
   Raw video may be large: copy it anyway if the disk has room (check df first; stop and report if < 50 GB free).
3. Upload: `rclone --config ~/aditya_rclone.conf copy ~/aditya_il_share/backup_kept_v2_2026-12-14 gtonedrive:il_kept_v2_backup_2026-12-14 -P`
   (rclone copy only).
4. Report: what was copied (sizes, file counts), the MGS session name and its episode count, the OneDrive
   folder, and anything that was missing.
