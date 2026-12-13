# T006: start the HG-IWR generalization campaign at pedsim_vmax 0.25, safety filter off
Status: done (campaign started and running; not finished)
When: 2026-12-13 17:10 EST on silverbolt (the container clock and its logs are CST, 1 h behind)

**Started 16:57:31 EST (15:57:31 in the logs). At 17:10, chunk 1 had finished 10 episodes and was on the 11th.**

## Done
1. Nothing was running: campaign status said "nothing running", and there was no roslaunch/il_eval in `il_aditya` or other sim process on the host.
2. All checks match:
   - `constants.py:214`: `VMAX = lp("VMAX", 0.25)`
   - `dgap_local_planner_params.yaml:12`: `projection_operator: false`
   - `base_bc: /root/il_data/models/aditya_ewan_r0_retrain_seed2`, checksum 36c34f14b1
   - `hg_iwr_r14: /root/il_data/models/aditya_ewan_hg_iwr_r14_seed0`, checksum 5f37989ee5
3. Created the plan `eval_plans/hg_iwr_generalization_vmax025_projoff.yaml`. The only differences are name, out_root and sg10 -> sg7:
   ```
   4c4
   < name: hg_iwr_generalization
   > name: hg_iwr_generalization_pedsim_vmax0.25_projop_off
   11c11
   < out_root: /root/share/evals   # the share folder: results land on the host disk, not in the container
   > out_root: /root/share/evals/pedsim_vmax0.25_projop_off   # results land on the host disk
   23c23
   <   - {name: il_eval_sg10_35ped_shelves, chunk: 15}
   >   - {name: il_eval_sg7_35ped_shelves, chunk: 15}
   ```
   The sg7 stage exists in `il_eval_heldout_v2.yaml`.
4. Wrote `/root/share/evals/pedsim_vmax0.25_projop_off/SETUP.txt` (host: `~/il_share/evals/pedsim_vmax0.25_projop_off/SETUP.txt`). HEADs:
   - arena-rosnav `b9a337ace`; local edits: `constants.py` (VMAX) and `task_generator_11312.yaml` (seed, scenario file, timeout)
   - simulation-setup `fc62229ae`; local edit: `dgap_local_planner_params.yaml`
   - dynamic_gap `3cdf8f189`; no tracked changes
5. `DISPLAY=:1 xhost +local:root` worked.
6. Started with the launcher, shard 1/1.

## Results
First status lines:
```
2026-12-13 15:57:31 campaign hg_iwr_generalization_pedsim_vmax0.25_projop_off shard 1/1: 10 jobs
2026-12-13 15:57:31 [1/10] base_bc on il_eval_v3_50ped_bottom_left -> /root/share/evals/pedsim_vmax0.25_projop_off/repeat_v3_50ped_bottom_left_base_bc
2026-12-13 15:57:31 base_bc: 5 x 30 episodes of il_eval_v3_50ped_bottom_left (il_eval_v3_50ped_bottom_left_x30.yaml), port 11312, model /root/il_data/models/aditya_ewan_r0_retrain_seed2
2026-12-13 15:57:31 chunk 1/5 starting
```
Checked on the running sim (read-only):
- `/pedsim_agents/input`: all 50 pedestrians have `vmax: 0.25`.
- `/rto/move_base_flex/DynamicGapPlannerROS/projection_operator`: `false`.
- The robot is driving (odom, up to 0.75 m/s), the session bag is growing, and the planner process has been up since launch.
- Episode progress comes from the session's `episodes.csv`. Chunk 1 has no `metrics.csv` yet, so I have no success rate or valid-episode count.
- Episode 9 ran about 121 s of sim time, which fits the 120 s timeout; the run then moved on to episode 10.

Rough duration: 10 episodes took about 12.5 min, so 150 episodes take about 3 h and all 10 jobs about 30 h, before any top-up chunks.

## Problems / needs
- No errors seen.
- **Monitoring:** `run_campaign.sh status` only reads `evals/campaign_*/campaign.log`, so it does not show this campaign's log, which is one folder deeper. Its `running:` lines and the `.out` tail do cover this run. Files to watch:
  - `~/il_share/evals/hg_iwr_generalization_vmax025_projoff_1of1.out`
  - `~/il_share/evals/pedsim_vmax0.25_projop_off/campaign_hg_iwr_generalization_pedsim_vmax0.25_projop_off/campaign.log`
- **Beyond the task:** I also ran `xhost +local:root` on `:1001`, which was not needed. It appears to be the same desktop session (same user and start time as `:1`). I left it, because I did not record whether the entry was already there. To undo: `DISPLAY=:1001 xhost -local:root`.
- I left a small read-only odom probe script at `/tmp/t006_probe.py` on the host.
