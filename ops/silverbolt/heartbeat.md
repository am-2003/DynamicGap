# silverbolt heartbeat
2026-12-25 16:16:16 EST

```
 16:16:16 up 21 days,  2:37,  1 user,  load average: 13.53, 13.13, 12.71
/dev/sda2       1.8T  431G  1.3T  25% /
container: Up 11 days
running: 3253549 /usr/bin/python3 /opt/ros/noetic/bin/roslaunch arena_bringup start_trials_t041_shadow.launch tm_modules:=benchmark benchmark_resume:=true record_data:=t
== /root/share/evals/hg_iwr_sg11_vmax025_projoff_1of1.out
| hg_iwr_r14 | 169 | 1.0 | 0 | 2.77 | 0.852 | 30.3 | 16.9 | 0.28 | 5.48 | 1.9 | 0.00013 | 8.6e-06 | 2.5e-18 | 0.29 | 5.9e-08 | 3.2e-28 |

wrote /root/share/evals/pedsim_vmax0.25_projop_off/campaign_hg_iwr_generalization_pedsim_vmax0.25_projop_off_sg11/comparison.csv and comparison.md
== /root/share/evals/hg_iwr_generalization_vmax025_projoff_1of2.out
| hg_iwr_r14 | 472 | 1.0 | 0 | 4.14 | 0.737 | 42.1 | 24.9 | 0.349 | 5.9 | 1.37 | 0.12 | 0.56 | 7.5e-05 | 7e-31 | 3.2e-08 | 0.44 |

wrote /root/share/evals/pedsim_vmax0.25_projop_off/campaign_hg_iwr_generalization_pedsim_vmax0.25_projop_off/comparison.csv and comparison.md
== /root/share/evals/pedsim_vmax0.25_projop_off/campaign_hg_iwr_generalization_pedsim_vmax0.25_projop_off_sg11/campaign.log
2026-12-14 16:31:11 [1/2] base_bc on il_eval_sg11_50ped -> /root/share/evals/pedsim_vmax0.25_projop_off/repeat_sg11_50ped_base_bc
2026-12-14 21:49:25   exit 0 after 5.3 h, 150 valid episodes
2026-12-14 21:49:25 [2/2] hg_iwr_r14 on il_eval_sg11_50ped -> /root/share/evals/pedsim_vmax0.25_projop_off/repeat_sg11_50ped_hg_iwr_r14
2026-12-15 01:32:29   109 valid < 130: top-up chunk 1 (180 episodes requested)
2026-12-15 02:31:53   exit 0 after 4.7 h, 169 valid episodes
2026-12-15 02:31:53 comparison: /root/arena_ws/src/planners/dynamic_gap/il_tools/il_eval_compare /root/arena_ws/src/planners/dynamic_gap/il_tools/eval_plans/hg_iwr_sg11_vmax025_projoff.yaml --out /roo
== /root/share/evals/pedsim_vmax0.25_projop_off/campaign_hg_iwr_generalization_pedsim_vmax0.25_projop_off/campaign.log
2026-12-14 14:37:46   96 valid < 130: top-up chunk 1 (165 episodes requested)
2026-12-14 15:02:18   111 valid < 130: top-up chunk 2 (180 episodes requested)
2026-12-14 15:28:35   123 valid < 130: top-up chunk 3 (195 episodes requested)
2026-12-14 16:02:57   127 valid < 130: top-up chunk 4 (210 episodes requested)
2026-12-14 16:29:29   exit 0 after 6.8 h, 142 valid episodes
2026-12-14 16:29:29 comparison: /root/arena_ws/src/planners/dynamic_gap/il_tools/il_eval_compare /root/arena_ws/src/planners/dynamic_gap/il_tools/eval_plans/hg_iwr_generalization_vmax025_projoff.yaml 
== /root/share/evals/pedsim_vmax0.25_projop_off/campaign_hg_iwr_generalization_pedsim_vmax0.25_projop_off_sg11/comparison.md (pooled)
## All stages pooled
| model | episodes | success | timeouts | contacts_per_ep | any_contact | time_to_goal_s | path_m | closest_median_m | contacts_per_min | gap_switches_per_s | p_any_contact | p_closest | p_contacts | p_contacts_per_min | p_success | p_time |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base_bc | 150 | 0.86 | 21 | 6.47 | 0.973 | 57.8 | 36.4 | 0.154 | 5.83 | 0.84 |  |  |  |  |  |  |
| hg_iwr_r14 | 169 | 1.0 | 0 | 2.77 | 0.852 | 30.3 | 16.9 | 0.28 | 5.48 | 1.9 | 0.00013 | 8.6e-06 | 2.5e-18 | 0.29 | 5.9e-08 | 3.2e-28 |
214:    VMAX = lp("VMAX", 0.25)
```
