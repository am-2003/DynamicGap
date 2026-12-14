# silverbolt heartbeat
2026-12-13 22:31:14 EST

```
 22:31:14 up 9 days,  8:52,  1 user,  load average: 3.12, 3.46, 4.06
/dev/sda2       1.8T  338G  1.4T  20% /
container: Up 7 hours
running: 2808 bash -ic mkdir -p /root/share/evals   il_eval_campaign '/root/arena_ws/src/planners/dynamic_gap/il_tools/eval_plans/hg_iwr_generalization_vmax025_projoff.y
2879 python3 /root/arena_ws/src/planners/dynamic_gap/il_tools/il_eval_campaign /root/arena_ws/src/planners/dynamic_gap/il_tools/eval_plans/hg_iwr_generalization
388447 python3 /root/arena_ws/src/planners/dynamic_gap/il_tools/il_eval_repeat hg_iwr_r14 /root/il_data/models/aditya_ewan_hg_iwr_r14_seed0 --stage il_eval_v3_5
435337 /usr/bin/python3 /opt/ros/noetic/bin/roslaunch -p 11312 arena_bringup start_trials.launch learned_gap_scorer:=true learned_gap_scorer_path:=/root/il_data
436958 /usr/bin/python3 /opt/ros/noetic/bin/roslaunch arena_bringup start_trials.launch tm_modules:=benchmark benchmark_resume:=true record_data:=true record_da
== /root/share/evals/hg_iwr_generalization_vmax025_projoff_1of1.out
2026-12-13 21:31:07 chunk 1 collision clips: 156 contacts, 73 clips
2026-12-13 21:31:07 chunk 1/5 exit 0 | so far: {"episodes_run": 30, "valid_episodes": 30, "aborted_episodes": 0, "collision_episodes": 28, "collision_rate": 0.9333, "success_rate": 1.0, "timeouts": 0,
2026-12-13 21:31:07 chunk 2/5 starting
== /root/share/evals/hg_iwr_generalization_2of2_pedsim_vmax0.5.out
| hg_iwr_r14 | 279 | 0.993 | 2 | 0.93 | 0.405 | 50.3 | 32.5 | 0.564 | 1.1 | 1.77 | 0.0018 | 2.8e-05 | 0.00016 | 6e-06 | 0.18 | 0.3 |

wrote /root/share/evals/campaign_hg_iwr_generalization/comparison.csv and comparison.md
== /root/share/evals/pedsim_vmax0.25_projop_off/campaign_hg_iwr_generalization_pedsim_vmax0.25_projop_off/campaign.log
2026-12-13 15:57:31 campaign hg_iwr_generalization_pedsim_vmax0.25_projop_off shard 1/1: 10 jobs
2026-12-13 15:57:31 [1/10] base_bc on il_eval_v3_50ped_bottom_left -> /root/share/evals/pedsim_vmax0.25_projop_off/repeat_v3_50ped_bottom_left_base_bc
2026-12-13 21:01:13   exit 0 after 5.1 h, 150 valid episodes
2026-12-13 21:01:13 [2/10] hg_iwr_r14 on il_eval_v3_50ped_bottom_left -> /root/share/evals/pedsim_vmax0.25_projop_off/repeat_v3_50ped_bottom_left_hg_iwr_r14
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
