# T010: add sg11 (both models) to the 0.25 / filter-off campaign, after shard 1/2 finishes on this PC

Approved by Aditya ("run on sg11 too"). Same settings and models as the running campaign; nothing else changes.
Do NOT stop or touch the running shard 1/2.

1. Find the sg11 stage in `il_eval_heldout_v2.yaml` (md5 must still be c501bf74e12e88c9211851f68492763e):
   `grep -n "sg11" <suite>`. Report its exact name, pedestrian count and map.
2. Write `/root/arena_ws/src/planners/dynamic_gap/il_tools/eval_plans/hg_iwr_sg11_vmax025_projoff.yaml`:
   a copy of `hg_iwr_generalization_vmax025_projoff.yaml` (do not edit that file) with only these changes:
   - `name: hg_iwr_generalization_pedsim_vmax0.25_projop_off_sg11`
   - `stages:` only the sg11 stage; `{name: <sg11 stage>, chunk: 15}` if it is a shelves map (like sg5/sg7), else plain.
   Keep from_suite, episodes 150, chunk 30, min_valid 130, max_extra_chunks 10, port 11312, out_root, models.
   Paste `diff` of the two plans. Dry run `--shard 1/1 --dry-run`: exactly 2 jobs (base_bc, hg_iwr_r14 on sg11).
3. Write host script `~/start_sg11_after_shard.sh` (log `~/start_sg11_after_shard.log`, timestamps):
   - wait, polling every 60 s, until `~/il_share/evals/pedsim_vmax0.25_projop_off/campaign_hg_iwr_generalization_pedsim_vmax0.25_projop_off/campaign.log`
     contains a line with `comparison:` written AFTER `2026-12-14 04:57` (the shard 1/2 run ends with the comparison step),
     AND `docker exec il_aditya pgrep -af "roslaunch|il_eval"` prints nothing for 2 checks in a row.
   - re-check `VMAX = lp("VMAX", 0.25)` and `projection_operator: false`; if either differs, log and exit 1.
   - `DISPLAY=:1 xhost +local:root`
   - `~/run_campaign.sh il_aditya /root/arena_ws/src/planners/dynamic_gap/il_tools/eval_plans/hg_iwr_sg11_vmax025_projoff.yaml 1/1`
   - after 10 min log the tail of the new campaign.log and the newest repeat.log.
4. Start it detached with `setsid nohup ... < /dev/null &`, confirm with pgrep, and report.
