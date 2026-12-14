# silverbolt heartbeat
2026-12-14 14:39:22 EST

```
 14:39:22 up 10 days,  1:00,  1 user,  load average: 6.11, 6.97, 5.96
/dev/sda2       1.8T  354G  1.4T  21% /
container: Up 12 hours
running: 161 bash -ic mkdir -p /root/share/evals   il_eval_campaign '/root/arena_ws/src/planners/dynamic_gap/il_tools/eval_plans/hg_iwr_generalization_vmax025_projoff.ya
231 python3 /root/arena_ws/src/planners/dynamic_gap/il_tools/il_eval_campaign /root/arena_ws/src/planners/dynamic_gap/il_tools/eval_plans/hg_iwr_generalization_
650683 python3 /root/arena_ws/src/planners/dynamic_gap/il_tools/il_eval_repeat hg_iwr_r14 /root/il_data/models/aditya_ewan_hg_iwr_r14_seed0 --stage il_eval_sg7_
917541 /usr/bin/python3 /opt/ros/noetic/bin/roslaunch arena_bringup start_trials.launch tm_modules:=benchmark benchmark_resume:=true record_data:=true record_da
== /root/share/evals/hg_iwr_generalization_vmax025_projoff_1of2.out
2026-12-14 13:36:24 chunk 8 collision clips: 141 contacts, 53 clips
2026-12-14 13:36:24 chunk 8/10 exit 0 | so far: {"episodes_run": 83, "valid_episodes": 78, "aborted_episodes": 0, "collision_episodes": 71, "collision_rate": 0.9103, "success_rate": 1.0, "timeouts": 0
2026-12-14 13:36:24 chunk 9/10 starting
== /root/share/evals/hg_iwr_generalization_vmax025_projoff_1of1.out
2026-12-14 01:15:19 [3/10] base_bc on il_eval_v7_50ped_bottom_right -> /root/share/evals/pedsim_vmax0.25_projop_off/repeat_v7_50ped_bottom_right_base_bc
2026-12-14 01:15:19 base_bc: 5 x 30 episodes of il_eval_v7_50ped_bottom_right (il_eval_v7_50ped_bottom_right_x30.yaml), port 11312, model /root/il_data/models/aditya_ewan_r0_retrain_seed2
2026-12-14 01:15:19 chunk 1/5 starting
== /root/share/evals/pedsim_vmax0.25_projop_off/campaign_hg_iwr_generalization_pedsim_vmax0.25_projop_off/campaign.log
2026-12-14 04:57:58   exit 0 after 1.9 h, 150 valid episodes
2026-12-14 04:57:58 [5/6] base_bc on il_eval_sg7_35ped_shelves -> /root/share/evals/pedsim_vmax0.25_projop_off/repeat_sg7_35ped_shelves_base_bc
2026-12-14 08:50:45   116 valid < 130: top-up chunk 1 (165 episodes requested)
2026-12-14 09:15:29   126 valid < 130: top-up chunk 2 (180 episodes requested)
2026-12-14 09:42:25   exit 0 after 4.7 h, 133 valid episodes
2026-12-14 09:42:25 [6/6] hg_iwr_r14 on il_eval_sg7_35ped_shelves -> /root/share/evals/pedsim_vmax0.25_projop_off/repeat_sg7_35ped_shelves_hg_iwr_r14
== /root/share/evals/pedsim_vmax0.25_projop_off/campaign_hg_iwr_generalization_pedsim_vmax0.25_projop_off_sg11/campaign.log
2026-12-14 08:36:48 campaign hg_iwr_generalization_pedsim_vmax0.25_projop_off_sg11 shard 1/1: 2 jobs
2026-12-14 08:36:48 [1/2] base_bc on il_eval_sg11_50ped -> /root/share/evals/pedsim_vmax0.25_projop_off/repeat_sg11_50ped_base_bc
2026-12-14 08:36:48   /root/arena_ws/src/planners/dynamic_gap/il_tools/il_eval_repeat base_bc /root/il_data/models/aditya_ewan_r0_retrain_seed2 --stage il_eval_sg11_50ped --from-suite il_eval_heldout_
2026-12-14 08:36:48 [2/2] hg_iwr_r14 on il_eval_sg11_50ped -> /root/share/evals/pedsim_vmax0.25_projop_off/repeat_sg11_50ped_hg_iwr_r14
2026-12-14 08:36:48   /root/arena_ws/src/planners/dynamic_gap/il_tools/il_eval_repeat hg_iwr_r14 /root/il_data/models/aditya_ewan_hg_iwr_r14_seed0 --stage il_eval_sg11_50ped --from-suite il_eval_heldo
== /root/share/evals/campaign_hg_iwr_generalization_pedsim_vmax0.5/comparison.md (pooled)
## All stages pooled
| model | episodes | success | timeouts | contacts_per_ep | any_contact | time_to_goal_s | path_m | closest_median_m | contacts_per_min | gap_switches_per_s | p_any_contact | p_closest | p_contacts | p_contacts_per_min | p_success | p_time |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base_bc | 281 | 0.975 | 7 | 1.42 | 0.537 | 52.6 | 34.7 | 0.492 | 1.57 | 1.35 |  |  |  |  |  |  |
| hg_iwr_r14 | 279 | 0.993 | 2 | 0.93 | 0.405 | 50.3 | 32.5 | 0.564 | 1.1 | 1.77 | 0.0018 | 2.8e-05 | 0.00016 | 6e-06 | 0.18 | 0.3 |
214:    VMAX = lp("VMAX", 0.25)
```
