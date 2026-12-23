# T037: upload the Ewan-replication DynamicGap run (T035/T036) to OneDrive

Aditya asked to put the Ewan replication results on OneDrive (gtonedrive, NOT any Google Drive). Run after T036.

1. Collect into `/root/share/ewan_replicate_jazz/` (cp, never mv): `/root/il_data/ewan_replicate_1222/` (sessions, bags,
   metrics_positions.csv), the launch log `/root/il_data/ewan_replicate_1222_launch.log`, the suite
   `ewan_replicate_1222.yaml` (benchmark suites folder), T036's scoring outputs if any, and a `README.md`: DynamicGap only,
   Ewan's 50ped_daniel (0_50ped_middle_start_v2..v11) + airport_lanes 1-5, 5 eps each, ped vmax 0.25, projection_operator
   false, holonomic true, pedsim T029 patch (force factor 0 really 0 = non-compliant), dynamic_gap mgs_bc; result on
   50ped_daniel: 5/50 episodes with contact (centre <= 0.55 m), all on v6, 50/50 goals; Ewan June: 29.6% (ff 0.3) / 37.6% ("0.0").
2. `rclone --config ~/aditya_rclone.conf copy ~/aditya_il_share/ewan_replicate_jazz gtonedrive:ewan_replicate_1222/jazz/`
   (host side). Never sync/move/delete. Verify sizes match (`rclone size` both sides, `rclone check --size-only`). Report totals.
Start no sim. Delete nothing.
