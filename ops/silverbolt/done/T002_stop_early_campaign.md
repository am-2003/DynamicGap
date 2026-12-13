# T002: stop the 0.25 campaign that started too early, and set its partial results aside

Status: done
When: 2026-12-13 14:51 on silverbolt

## Done
- Confirmed it was running (`~/run_campaign.sh il_aditya status` + `docker exec il_aditya pgrep -af "roslaunch|il_eval"`): the running job was `il_eval_campaign hg_iwr_generalization_vmax025.yaml --shard 2/2`, writing to `hg_iwr_generalization_vmax025_2of2.out`. Nothing else was running. Details below.
- Stopped it: `docker restart il_aditya` (allowed by this task). Waited 20 s; `docker exec il_aditya pgrep -af "roslaunch|il_eval"` printed nothing (exit 1 = no matches).
- Set partial results aside, no deletion (inside the container):
  - `mkdir -p /root/share/evals/_discarded`
  - `mv /root/share/evals/pedsim_vmax0.25 -> /root/share/evals/_discarded/pedsim_vmax0.25_started_early_20261213_1451`
  - `mv /root/share/evals/hg_iwr_generalization_vmax025_2of2.out -> /root/share/evals/_discarded/`
- Verified the original paths no longer exist and the two items now sit under `_discarded/`.

## Results
- What was running (from the `.out` log and process list):
  - Campaign: `hg_iwr_generalization_vmax025.yaml`, shard 2/2
  - Stage: `[1/4] base_bc` on `il_eval_v7_50ped_bottom_right` (model `/root/il_data/models/aditya_ewan_r0_retrain_seed2`), chunk **1/5** starting (5 x 30 episodes, port 11312)
  - Start time: **2026-12-13 14:27:08** (first log line and `chunk 1/5 starting`)
- Partial results now at:
  - `/root/share/evals/_discarded/pedsim_vmax0.25_started_early_20261213_1451/` (contains `campaign_hg_iwr_generalization_pedsim_vmax0.25/` and `repeat_v7_50ped_bottom_right_base_bc/`)
  - `/root/share/evals/_discarded/hg_iwr_generalization_vmax025_2of2.out` (453 bytes, log through chunk 1/5 start only)
- Container restarted cleanly; no `roslaunch`/`il_eval` processes remain. The 0.5 campaign results and other eval folders under `/root/share/evals/` were left untouched.

## Problems / needs
- None. The campaign was only ~24 min in (barely into chunk 1/5), so the discarded partial data is minimal.
