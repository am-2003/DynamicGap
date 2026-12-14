# silverbolt heartbeat
2026-12-14 18:10:34 EST

```
 18:10:34 up 10 days,  4:31,  1 user,  load average: 6.21, 5.00, 4.89
/dev/sda2       1.8T  358G  1.4T  21% /
container: Up 16 hours
running: 1134295 bash -ic mkdir -p /root/share/evals   il_eval_campaign '/root/arena_ws/src/planners/dynamic_gap/il_tools/eval_plans/hg_iwr_sg11_vmax025_projoff.yaml' --
1134367 python3 /root/arena_ws/src/planners/dynamic_gap/il_tools/il_eval_campaign /root/arena_ws/src/planners/dynamic_gap/il_tools/eval_plans/hg_iwr_sg11_vmax02
1134368 python3 /root/arena_ws/src/planners/dynamic_gap/il_tools/il_eval_repeat base_bc /root/il_data/models/aditya_ewan_r0_retrain_seed2 --stage il_eval_sg11_5
1135999 /usr/bin/python3 /opt/ros/noetic/bin/roslaunch arena_bringup start_trials.launch tm_modules:=benchmark benchmark_resume:=true record_data:=true record_d
== /root/share/evals/hg_iwr_sg11_vmax025_projoff_1of1.out
2026-12-14 16:31:11 [1/2] base_bc on il_eval_sg11_50ped -> /root/share/evals/pedsim_vmax0.25_projop_off/repeat_sg11_50ped_base_bc
2026-12-14 16:31:11 base_bc: 5 x 30 episodes of il_eval_sg11_50ped (il_eval_sg11_50ped_x30.yaml), port 11312, model /root/il_data/models/aditya_ewan_r0_retrain_seed2
2026-12-14 16:31:11 chunk 1/5 starting
== /root/share/evals/hg_iwr_generalization_vmax025_projoff_1of2.out
| hg_iwr_r14 | 472 | 1.0 | 0 | 4.14 | 0.737 | 42.1 | 24.9 | 0.349 | 5.9 | 1.37 | 0.12 | 0.56 | 7.5e-05 | 7e-31 | 3.2e-08 | 0.44 |

wrote /root/share/evals/pedsim_vmax0.25_projop_off/campaign_hg_iwr_generalization_pedsim_vmax0.25_projop_off/comparison.csv and comparison.md
== /root/share/evals/pedsim_vmax0.25_projop_off/campaign_hg_iwr_generalization_pedsim_vmax0.25_projop_off_sg11/campaign.log
2026-12-14 08:36:48 [1/2] base_bc on il_eval_sg11_50ped -> /root/share/evals/pedsim_vmax0.25_projop_off/repeat_sg11_50ped_base_bc
2026-12-14 08:36:48   /root/arena_ws/src/planners/dynamic_gap/il_tools/il_eval_repeat base_bc /root/il_data/models/aditya_ewan_r0_retrain_seed2 --stage il_eval_sg11_50ped --from-suite il_eval_heldout_
2026-12-14 08:36:48 [2/2] hg_iwr_r14 on il_eval_sg11_50ped -> /root/share/evals/pedsim_vmax0.25_projop_off/repeat_sg11_50ped_hg_iwr_r14
2026-12-14 08:36:48   /root/arena_ws/src/planners/dynamic_gap/il_tools/il_eval_repeat hg_iwr_r14 /root/il_data/models/aditya_ewan_hg_iwr_r14_seed0 --stage il_eval_sg11_50ped --from-suite il_eval_heldo
2026-12-14 16:31:11 campaign hg_iwr_generalization_pedsim_vmax0.25_projop_off_sg11 shard 1/1: 2 jobs
2026-12-14 16:31:11 [1/2] base_bc on il_eval_sg11_50ped -> /root/share/evals/pedsim_vmax0.25_projop_off/repeat_sg11_50ped_base_bc
== /root/share/evals/pedsim_vmax0.25_projop_off/campaign_hg_iwr_generalization_pedsim_vmax0.25_projop_off/campaign.log
2026-12-14 14:37:46   96 valid < 130: top-up chunk 1 (165 episodes requested)
2026-12-14 15:02:18   111 valid < 130: top-up chunk 2 (180 episodes requested)
2026-12-14 15:28:35   123 valid < 130: top-up chunk 3 (195 episodes requested)
2026-12-14 16:02:57   127 valid < 130: top-up chunk 4 (210 episodes requested)
2026-12-14 16:29:29   exit 0 after 6.8 h, 142 valid episodes
2026-12-14 16:29:29 comparison: /root/arena_ws/src/planners/dynamic_gap/il_tools/il_eval_compare /root/arena_ws/src/planners/dynamic_gap/il_tools/eval_plans/hg_iwr_generalization_vmax025_projoff.yaml 
== /root/share/evals/pedsim_vmax0.25_projop_off/campaign_hg_iwr_generalization_pedsim_vmax0.25_projop_off/comparison.md (pooled)
## All stages pooled
| model | episodes | success | timeouts | contacts_per_ep | any_contact | time_to_goal_s | path_m | closest_median_m | contacts_per_min | gap_switches_per_s | p_any_contact | p_closest | p_contacts | p_contacts_per_min | p_success | p_time |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base_bc | 433 | 0.947 | 23 | 3.13 | 0.691 | 43.6 | 27.7 | 0.319 | 3.93 | 1.0 |  |  |  |  |  |  |
| hg_iwr_r14 | 472 | 1.0 | 0 | 4.14 | 0.737 | 42.1 | 24.9 | 0.349 | 5.9 | 1.37 | 0.12 | 0.56 | 7.5e-05 | 7e-31 | 3.2e-08 | 0.44 |
214:    VMAX = lp("VMAX", 0.25)
```
