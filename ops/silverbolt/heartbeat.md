# silverbolt heartbeat
2026-12-14 02:34:28 EST

```
 02:34:28 up 9 days, 12:55,  1 user,  load average: 4.03, 4.20, 4.50
/dev/sda2       1.8T  341G  1.4T  20% /
container: Up 17 minutes
running: 161 bash -ic mkdir -p /root/share/evals   il_eval_campaign '/root/arena_ws/src/planners/dynamic_gap/il_tools/eval_plans/hg_iwr_generalization_vmax025_projoff.ya
231 python3 /root/arena_ws/src/planners/dynamic_gap/il_tools/il_eval_campaign /root/arena_ws/src/planners/dynamic_gap/il_tools/eval_plans/hg_iwr_generalization_
234 python3 /root/arena_ws/src/planners/dynamic_gap/il_tools/il_eval_repeat base_bc /root/il_data/models/aditya_ewan_r0_retrain_seed2 --stage il_eval_v10_50ped_
1864 /usr/bin/python3 /opt/ros/noetic/bin/roslaunch arena_bringup start_trials.launch tm_modules:=benchmark benchmark_resume:=true record_data:=true record_data
== /root/share/evals/hg_iwr_generalization_vmax025_projoff_1of2.out
2026-12-14 01:16:57 [3/6] base_bc on il_eval_v10_50ped_bottom_right -> /root/share/evals/pedsim_vmax0.25_projop_off/repeat_v10_50ped_bottom_right_base_bc
2026-12-14 01:16:57 base_bc: 5 x 30 episodes of il_eval_v10_50ped_bottom_right (il_eval_v10_50ped_bottom_right_x30.yaml), port 11312, model /root/il_data/models/aditya_ewan_r0_retrain_seed2
2026-12-14 01:16:57 chunk 1/5 starting
== /root/share/evals/hg_iwr_generalization_vmax025_projoff_1of1.out
2026-12-14 01:15:19 [3/10] base_bc on il_eval_v7_50ped_bottom_right -> /root/share/evals/pedsim_vmax0.25_projop_off/repeat_v7_50ped_bottom_right_base_bc
2026-12-14 01:15:19 base_bc: 5 x 30 episodes of il_eval_v7_50ped_bottom_right (il_eval_v7_50ped_bottom_right_x30.yaml), port 11312, model /root/il_data/models/aditya_ewan_r0_retrain_seed2
2026-12-14 01:15:19 chunk 1/5 starting
== /root/share/evals/pedsim_vmax0.25_projop_off/campaign_hg_iwr_generalization_pedsim_vmax0.25_projop_off/campaign.log
2026-12-14 01:16:56 campaign hg_iwr_generalization_pedsim_vmax0.25_projop_off shard 1/2: 6 jobs
2026-12-14 01:16:56 [1/6] base_bc on il_eval_v3_50ped_bottom_left -> /root/share/evals/pedsim_vmax0.25_projop_off/repeat_v3_50ped_bottom_left_base_bc
2026-12-14 01:16:57   exit 0 after 0.0 h, 150 valid episodes
2026-12-14 01:16:57 [2/6] hg_iwr_r14 on il_eval_v3_50ped_bottom_left -> /root/share/evals/pedsim_vmax0.25_projop_off/repeat_v3_50ped_bottom_left_hg_iwr_r14
2026-12-14 01:16:57   exit 0 after 0.0 h, 180 valid episodes
2026-12-14 01:16:57 [3/6] base_bc on il_eval_v10_50ped_bottom_right -> /root/share/evals/pedsim_vmax0.25_projop_off/repeat_v10_50ped_bottom_right_base_bc
== /root/share/evals/campaign_hg_iwr_generalization_pedsim_vmax0.5/campaign.log
2026-12-09 15:06:22   109 valid < 130: top-up chunk 3 (195 episodes requested)
2026-12-09 15:26:33   124 valid < 130: top-up chunk 4 (210 episodes requested)
2026-12-09 16:01:48   125 valid < 130: top-up chunk 5 (225 episodes requested)
2026-12-09 16:36:03   127 valid < 130: top-up chunk 6 (240 episodes requested)
2026-12-09 16:57:57   exit 0 after 6.9 h, 142 valid episodes
2026-12-09 16:57:57 comparison: /root/arena_ws/src/planners/dynamic_gap/il_tools/il_eval_compare /root/arena_ws/src/planners/dynamic_gap/il_tools/eval_plans/hg_iwr_generalization.yaml --out /root/shar
== /root/share/evals/campaign_hg_iwr_generalization_pedsim_vmax0.5/comparison.md (pooled)
## All stages pooled
| model | episodes | success | timeouts | contacts_per_ep | any_contact | time_to_goal_s | path_m | closest_median_m | contacts_per_min | gap_switches_per_s | p_any_contact | p_closest | p_contacts | p_contacts_per_min | p_success | p_time |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base_bc | 281 | 0.975 | 7 | 1.42 | 0.537 | 52.6 | 34.7 | 0.492 | 1.57 | 1.35 |  |  |  |  |  |  |
| hg_iwr_r14 | 279 | 0.993 | 2 | 0.93 | 0.405 | 50.3 | 32.5 | 0.564 | 1.1 | 1.77 | 0.0018 | 2.8e-05 | 0.00016 | 6e-06 | 0.18 | 0.3 |
214:    VMAX = lp("VMAX", 0.25)
```
