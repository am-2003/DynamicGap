# jazz heartbeat
2026-12-14 01:36:26 EST

```
 01:36:26 up 21 days,  8:40,  1 user,  load average: 8.54, 8.01, 5.86
/dev/nvme1n1p2  1.9T  182G  1.6T  11% /
container: Up 32 hours
running: 276774 bash -ic mkdir -p /root/share/evals   il_eval_campaign '/root/arena_ws/src/planners/dynamic_gap/il_tools/eval_plans/hg_iwr_generalization_vmax025_projoff
276846 python3 /root/arena_ws/src/planners/dynamic_gap/il_tools/il_eval_campaign /root/arena_ws/src/planners/dynamic_gap/il_tools/eval_plans/hg_iwr_generalizati
276847 python3 /root/arena_ws/src/planners/dynamic_gap/il_tools/il_eval_repeat base_bc /root/il_data/models/aditya_ewan_r0_retrain_seed2 --stage il_eval_v7_50pe
278608 /usr/bin/python3 /opt/ros/noetic/bin/roslaunch arena_bringup start_trials.launch tm_modules:=benchmark benchmark_resume:=true record_data:=true record_da
== /root/share/evals/hg_iwr_generalization_vmax025_projoff_2of2.out
2026-12-14 00:22:07 [1/4] base_bc on il_eval_v7_50ped_bottom_right -> /root/share/evals/pedsim_vmax0.25_projop_off/repeat_v7_50ped_bottom_right_base_bc
2026-12-14 00:22:07 base_bc: 5 x 30 episodes of il_eval_v7_50ped_bottom_right (il_eval_v7_50ped_bottom_right_x30.yaml), port 11312, model /root/il_data/models/aditya_ewan_r0_retrain_seed2
2026-12-14 00:22:07 chunk 1/5 starting
== /root/share/evals/hg_iwr_generalization_1of2_pedsim_vmax0.5.out
| hg_iwr_r14 | 437 | 1.0 | 0 | 1.22 | 0.453 | 40.5 | 25.8 | 0.541 | 1.81 | 1.68 | 5.5e-15 | 2.2e-18 | 6.6e-22 | 5e-46 | 1.3e-11 | 3.9e-16 |

wrote /root/share/evals/campaign_hg_iwr_generalization/comparison.csv and comparison.md
== /root/share/evals/pedsim_vmax0.25_projop_off/campaign_hg_iwr_generalization_pedsim_vmax0.25_projop_off/campaign.log
2026-12-14 00:21:44 [3/4] base_bc on il_eval_sg5_35ped_shelves -> /root/share/evals/pedsim_vmax0.25_projop_off/repeat_sg5_35ped_shelves_base_bc
2026-12-14 00:21:44   /root/arena_ws/src/planners/dynamic_gap/il_tools/il_eval_repeat base_bc /root/il_data/models/aditya_ewan_r0_retrain_seed2 --stage il_eval_sg5_35ped_shelves --from-suite il_eval_h
2026-12-14 00:21:44 [4/4] hg_iwr_r14 on il_eval_sg5_35ped_shelves -> /root/share/evals/pedsim_vmax0.25_projop_off/repeat_sg5_35ped_shelves_hg_iwr_r14
2026-12-14 00:21:44   /root/arena_ws/src/planners/dynamic_gap/il_tools/il_eval_repeat hg_iwr_r14 /root/il_data/models/aditya_ewan_hg_iwr_r14_seed0 --stage il_eval_sg5_35ped_shelves --from-suite il_eva
2026-12-14 00:22:07 campaign hg_iwr_generalization_pedsim_vmax0.25_projop_off shard 2/2: 4 jobs
2026-12-14 00:22:07 [1/4] base_bc on il_eval_v7_50ped_bottom_right -> /root/share/evals/pedsim_vmax0.25_projop_off/repeat_v7_50ped_bottom_right_base_bc
== /root/share/evals/campaign_hg_iwr_generalization_pedsim_vmax0.5/campaign.log
2026-12-09 17:49:21   123 valid < 130: top-up chunk 2 (180 episodes requested)
2026-12-09 18:12:29   exit 0 after 5.0 h, 137 valid episodes
2026-12-09 18:12:29 comparison: /root/arena_ws/src/planners/dynamic_gap/il_tools/il_eval_compare /root/arena_ws/src/planners/dynamic_gap/il_tools/eval_plans/hg_iwr_generalization.yaml --out /root/shar
2026-12-10 12:07:00 comparison: /root/arena_ws/src/planners/dynamic_gap/il_tools/il_eval_compare /root/arena_ws/src/planners/dynamic_gap/il_tools/eval_plans/hg_iwr_generalization.yaml --out /root/shar
2026-12-10 12:14:16 comparison: /root/arena_ws/src/planners/dynamic_gap/il_tools/il_eval_compare /root/arena_ws/src/planners/dynamic_gap/il_tools/eval_plans/hg_iwr_generalization.yaml --out /root/shar
2026-12-12 10:13:27 comparison: /root/arena_ws/src/planners/dynamic_gap/il_tools/il_eval_compare /root/arena_ws/src/planners/dynamic_gap/il_tools/eval_plans/hg_iwr_generalization.yaml --out /root/shar
== /root/share/evals/campaign_hg_iwr_generalization_pedsim_vmax0.5/comparison.md (pooled)
## All stages pooled
| model | episodes | success | timeouts | contacts_per_ep | any_contact | time_to_goal_s | path_m | closest_median_m | contacts_per_min | gap_switches_per_s | p_any_contact | p_closest | p_contacts | p_contacts_per_min | p_success | p_time |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base_bc | 715 | 0.941 | 42 | 2.57 | 0.645 | 50.7 | 32.8 | 0.348 | 2.82 | 1.32 |  |  |  |  |  |  |
| hg_iwr_r14 | 716 | 0.997 | 2 | 1.11 | 0.434 | 44.3 | 28.4 | 0.552 | 1.49 | 1.72 | 1.4e-15 | 8.9e-21 | 1.2e-22 | 6.5e-54 | 3.3e-11 | 4.6e-13 |
214:    VMAX = lp("VMAX", 0.25)
```
