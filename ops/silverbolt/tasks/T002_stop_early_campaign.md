# T002: stop the 0.25 campaign that started too early, and set its partial results aside

The 0.25 campaign (hg_iwr_generalization_vmax025, shard 2/2) was started by an earlier run of T001
before the parity check. Nothing may run until both PCs are confirmed identical, so stop it.

1. Confirm it is running: `~/run_campaign.sh il_aditya status` (expect il_eval_campaign with
   hg_iwr_generalization_vmax025.yaml). If something else is running, stop here and report.
2. Stop it: `docker restart il_aditya` (this task allows it), then wait 20 s and check
   `docker exec il_aditya pgrep -af "roslaunch|il_eval"` prints nothing.
3. Set the partial results aside, without deleting (inside the container):
   `mkdir -p /root/share/evals/_discarded && mv /root/share/evals/pedsim_vmax0.25 /root/share/evals/_discarded/pedsim_vmax0.25_started_early_$(date +%Y%m%d_%H%M)`
   and `mv /root/share/evals/hg_iwr_generalization_vmax025_2of2.out` into the same `_discarded` folder.
4. Report what was running (stage, chunk, start time), that it stopped, and where the partial results went.
