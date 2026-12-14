# T007: after job 2 finishes, restart the 0.25 campaign as shard 1/2 (jazz takes shard 2/2)

Approved by Aditya: split the rest of the campaign with jazz, same settings. Stages are sharded by
index (`i % 2`): shard 1/2 = v3, v10, sg7 (this PC); shard 2/2 = v7, sg5 (jazz). Both models of a
stage stay on one PC. v3 is already done here (job 1) or finishing (job 2); il_eval_repeat skips
finished chunks, so the restarted shard re-reads v3 and moves on to v10.

Do NOT interrupt job 2 (hg_iwr_r14 on v3). The switch happens only after it finishes.

1. Read-only checks, report them:
   - `C=~/il_share/evals/pedsim_vmax0.25_projop_off/campaign_hg_iwr_generalization_pedsim_vmax0.25_projop_off`;
     `cat $C/status.csv` (expect 1 row now, job 1) and `tail -5 $C/campaign.log`.
   - `md5sum` of the plan inside the container:
     `/root/arena_ws/src/planners/dynamic_gap/il_tools/eval_plans/hg_iwr_generalization_vmax025_projoff.yaml`
     Expected `0fe8c3c7929a966c287889dcbb57bec0`. Paste the file in the report either way.
   - `md5sum` of il_tools/il_eval_campaign, il_eval_repeat, il_eval_model and
     `/root/arena_ws/src/arena/arena-rosnav/arena_bringup/configs/benchmark/suites/il_eval_heldout_v2.yaml`
     (find the suite with `find /root/arena_ws -name il_eval_heldout_v2.yaml` if that path is wrong).
   If job 2 has ALREADY finished and job 3 started, go straight to the switch steps below yourself.
2. Write the host script `~/switch_to_shard1of2.sh` (bash, logs to `~/switch_to_shard1of2.log` with timestamps):
   - loop: every 20 s, until `$C/status.csv` has 2 rows (job 2 finished).
   - then wait 60 s (job 3 begins: base_bc on il_eval_v7_50ped_bottom_right).
   - stop: `docker restart il_aditya` (same as T002), wait 20 s,
     check `docker exec il_aditya pgrep -af "roslaunch|il_eval"` prints nothing; if it does, log it and exit 1 (do not start anything).
   - set job 3's partial output aside (no deletion):
     `mkdir -p ~/il_share/evals/_discarded` and
     `mv ~/il_share/evals/pedsim_vmax0.25_projop_off/repeat_v7_50ped_bottom_right_base_bc ~/il_share/evals/_discarded/repeat_v7_50ped_bottom_right_base_bc_silverbolt_$(date +%Y%m%d_%H%M)`
     (only if it exists). Log the move.
   - `DISPLAY=:1 xhost +local:root`
   - start: `~/run_campaign.sh il_aditya /root/arena_ws/src/planners/dynamic_gap/il_tools/eval_plans/hg_iwr_generalization_vmax025_projoff.yaml 1/2`
   - wait 5 min, then log `tail -15 $C/campaign.log` and the newest repeat.log under the v10 folders.
3. Start it detached: `setsid nohup bash ~/switch_to_shard1of2.sh >> ~/switch_to_shard1of2.log 2>&1 < /dev/null &`
   and confirm with `pgrep -af switch_to_shard1of2`.
4. Report: step-1 results, the script, that it is waiting. Do not wait for job 2 yourself.

Expected after the switch: campaign.log shows `shard 1/2: 6 jobs`, the two v3 jobs log
"chunk N done before, skipped" for all chunks, and job [3/6] is base_bc on il_eval_v10_50ped_bottom_right.
