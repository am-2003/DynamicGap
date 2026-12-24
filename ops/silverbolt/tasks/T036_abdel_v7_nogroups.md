# T036 (silverbolt): run Dean's v7 without group code, DynamicGap, 10 episodes (after T035)

Aditya authorised this. Follow-up to T034 (groups unsupported here). New file
`ops/silverbolt/t034/dean_clusters_6x4_tight_sp0.65_v7_nogroups.json` (md5 a0b0a7125a3936cc164c6700b226d4e1): identical to v7 except
each cluster member's waypoints are shifted in y by its formation offset, so clusters walk as parallel blocks; `pedestrian_groups`
disabled. Install next to v7 (no overwrite). Then do T034 steps 3–5 with this file, run name `silverbolt_abdel_v7_nogroups`,
suite `abdel_v7_nogroups_rec.yaml`, data root `/root/il_data/abdel_v7_nogroups_rec`, outputs `ops/silverbolt/abdel_v7_nogroups/`,
upload `gtonedrive:abdel_v7_cluster/silverbolt_nogroups/`. In the first episode confirm from `/pedsim_simulator/pedsim_agents_data`:
wall agents ~0.72 m/s, others ≤ 0.25, and how far cluster members drift from their formation (max lateral spread per cluster at
t = 5, 10, 15 s). Report per episode: result, time, contacts (min distance, robot speed), and north gap (crossing above y = 12 at
x = 14.4, the C2 cluster's x) vs bottom gap, as in Dean's figure. If T035 is still running, wait (one sim at a time).
