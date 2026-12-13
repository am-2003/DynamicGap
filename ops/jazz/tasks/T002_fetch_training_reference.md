# T002: bring the training sessions' recorded versions into the ops repo (no machine changes)

Aditya uploaded `training_versions.tgz` from sunstreaker to OneDrive:
`gtonedrive:il_training_reference/training_versions.tgz` (versions.yaml, params.yaml and versions/*.diff of
the sessions the evaluated models were trained on: Ewan's dgap_26-11-11_* base sessions and the
hg_dagger_ewan_r* rounds). ~60 KB, 52 files.

1. `rclone --config ~/aditya_rclone.conf copy gtonedrive:il_training_reference/training_versions.tgz /tmp/trainref/`
   If it is not there yet, wait 5 minutes and try once more; if still missing, report needs-human.
2. Unpack into the ops clone: `mkdir -p ops/jazz/reference_training && tar xzf /tmp/trainref/training_versions.tgz -C ops/jazz/reference_training`
3. Report the list of sessions found (folder names), and for each: the commits in its versions.yaml
   (arena-rosnav, arena_bringup, simulation-setup, dynamic_gap, pedsim if listed), whether each repo
   was dirty, and the `projection_operator` and ped VMAX values visible in its diffs/params.
   A compact table is enough. Change nothing on the machine.
