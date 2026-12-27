# jazz heartbeat
2026-12-27 01:41:07 EST

```
 01:41:07 up 34 days,  8:45,  1 user,  load average: 10.52, 9.49, 9.27
/dev/nvme1n1p2  1.9T  286G  1.5T  17% /
container: Up 2 weeks
running: 999740 bash -c source /root/.bashrc_il; export DISPLAY=:1; roslaunch arena_bringup start_trials_t041_model.launch benchmark_launch_file:=start_trials_t041_model
999861 /usr/bin/python3 /opt/ros/noetic/bin/roslaunch arena_bringup start_trials_t041_model.launch benchmark_launch_file:=start_trials_t041_model.launch tm_modu
== /root/share/evals/hg_iwr_generalization_vmax025_projoff_2of2.out
| hg_iwr_r14 | 270 | 0.993 | 2 | 1.69 | 0.581 | 51.4 | 33.2 | 0.5 | 1.95 | 1.63 | 1.6e-06 | 4e-09 | 2.7e-07 | 3.4e-11 | 1.0 | 0.19 |

wrote /root/share/evals/pedsim_vmax0.25_projop_off/campaign_hg_iwr_generalization_pedsim_vmax0.25_projop_off/comparison.csv and comparison.md
== /root/share/evals/hg_iwr_generalization_1of2_pedsim_vmax0.5.out
| hg_iwr_r14 | 437 | 1.0 | 0 | 1.22 | 0.453 | 40.5 | 25.8 | 0.541 | 1.81 | 1.68 | 5.5e-15 | 2.2e-18 | 6.6e-22 | 5e-46 | 1.3e-11 | 3.9e-16 |

wrote /root/share/evals/campaign_hg_iwr_generalization/comparison.csv and comparison.md
== /root/share/evals/pedsim_vmax0.25_projop_off/campaign_hg_iwr_generalization_pedsim_vmax0.25_projop_off/campaign.log
2026-12-15 02:57:01   80 valid < 130: top-up chunk 7 (255 episodes requested)
2026-12-15 03:07:51   81 valid < 130: top-up chunk 8 (270 episodes requested)
2026-12-15 03:40:38   84 valid < 130: top-up chunk 9 (285 episodes requested)
2026-12-15 04:02:59   99 valid < 130: top-up chunk 10 (300 episodes requested)
2026-12-15 04:23:56   exit 0 after 9.9 h, 114 valid episodes
2026-12-15 04:23:56 comparison: /root/arena_ws/src/planners/dynamic_gap/il_tools/il_eval_compare /root/arena_ws/src/planners/dynamic_gap/il_tools/eval_plans/hg_iwr_generalization_vmax025_projoff.yaml 
== /root/share/evals/campaign_hg_iwr_generalization_pedsim_vmax0.5/campaign.log
2026-12-09 17:49:21   123 valid < 130: top-up chunk 2 (180 episodes requested)
2026-12-09 18:12:29   exit 0 after 5.0 h, 137 valid episodes
2026-12-09 18:12:29 comparison: /root/arena_ws/src/planners/dynamic_gap/il_tools/il_eval_compare /root/arena_ws/src/planners/dynamic_gap/il_tools/eval_plans/hg_iwr_generalization.yaml --out /root/shar
2026-12-10 12:07:00 comparison: /root/arena_ws/src/planners/dynamic_gap/il_tools/il_eval_compare /root/arena_ws/src/planners/dynamic_gap/il_tools/eval_plans/hg_iwr_generalization.yaml --out /root/shar
2026-12-10 12:14:16 comparison: /root/arena_ws/src/planners/dynamic_gap/il_tools/il_eval_compare /root/arena_ws/src/planners/dynamic_gap/il_tools/eval_plans/hg_iwr_generalization.yaml --out /root/shar
2026-12-12 10:13:27 comparison: /root/arena_ws/src/planners/dynamic_gap/il_tools/il_eval_compare /root/arena_ws/src/planners/dynamic_gap/il_tools/eval_plans/hg_iwr_generalization.yaml --out /root/shar
== /root/share/evals/pedsim_vmax0.25_projop_off/campaign_hg_iwr_generalization_pedsim_vmax0.25_projop_off/comparison.md (pooled)
## All stages pooled
| model | episodes | success | timeouts | contacts_per_ep | any_contact | time_to_goal_s | path_m | closest_median_m | contacts_per_min | gap_switches_per_s | p_any_contact | p_closest | p_contacts | p_contacts_per_min | p_success | p_time |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base_bc | 276 | 0.989 | 3 | 2.63 | 0.775 | 53.8 | 34.8 | 0.384 | 2.89 | 1.02 |  |  |  |  |  |  |
| hg_iwr_r14 | 270 | 0.993 | 2 | 1.69 | 0.581 | 51.4 | 33.2 | 0.5 | 1.95 | 1.63 | 1.6e-06 | 4e-09 | 2.7e-07 | 3.4e-11 | 1.0 | 0.19 |
214:    VMAX = lp("VMAX", 0.25)
```
