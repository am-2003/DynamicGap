# silverbolt heartbeat
2026-12-13 16:16:48 EST

```
 16:16:48 up 9 days,  2:37,  1 user,  load average: 0.36, 0.58, 1.18
/dev/sda2       1.8T  331G  1.4T  20% /
container: Up 26 minutes
running: nothing
== /root/share/evals/hg_iwr_generalization_2of2_pedsim_vmax0.5.out
| hg_iwr_r14 | 279 | 0.993 | 2 | 0.93 | 0.405 | 50.3 | 32.5 | 0.564 | 1.1 | 1.77 | 0.0018 | 2.8e-05 | 0.00016 | 6e-06 | 0.18 | 0.3 |

wrote /root/share/evals/campaign_hg_iwr_generalization/comparison.csv and comparison.md
== /root/share/evals/campaign_hg_iwr_generalization_pedsim_vmax0.5/campaign.log
2026-12-09 15:06:22   109 valid < 130: top-up chunk 3 (195 episodes requested)
2026-12-09 15:26:33   124 valid < 130: top-up chunk 4 (210 episodes requested)
2026-12-09 16:01:48   125 valid < 130: top-up chunk 5 (225 episodes requested)
2026-12-09 16:36:03   127 valid < 130: top-up chunk 6 (240 episodes requested)
2026-12-09 16:57:57   exit 0 after 6.9 h, 142 valid episodes
2026-12-09 16:57:57 comparison: /root/arena_ws/src/planners/dynamic_gap/il_tools/il_eval_compare /root/arena_ws/src/planners/dynamic_gap/il_tools/eval_plans/hg_iwr_generalization.yaml --out /root/shar
== /root/share/evals/_failed_attempts/campaign_hg_iwr_generalization/campaign.log
2026-12-08 13:56:37   exit 0 after 0.0 h
2026-12-08 13:56:37 [3/4] base_bc on il_eval_sg5_35ped_shelves -> /root/share/evals/repeat_sg5_35ped_shelves_base_bc
2026-12-08 13:56:38   exit 0 after 0.0 h
2026-12-08 13:56:38 [4/4] hg_iwr_r14 on il_eval_sg5_35ped_shelves -> /root/share/evals/repeat_sg5_35ped_shelves_hg_iwr_r14
2026-12-08 13:56:39   exit 0 after 0.0 h
2026-12-08 13:56:39 comparison: /root/arena_ws/src/planners/dynamic_gap/il_tools/il_eval_compare /root/arena_ws/src/planners/dynamic_gap/il_tools/eval_plans/hg_iwr_generalization.yaml --out /root/shar
== /root/share/evals/campaign_hg_iwr_generalization_pedsim_vmax0.5/comparison.md (pooled)
## All stages pooled
| model | episodes | success | timeouts | contacts_per_ep | any_contact | time_to_goal_s | path_m | closest_median_m | contacts_per_min | gap_switches_per_s | p_any_contact | p_closest | p_contacts | p_contacts_per_min | p_success | p_time |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base_bc | 281 | 0.975 | 7 | 1.42 | 0.537 | 52.6 | 34.7 | 0.492 | 1.57 | 1.35 |  |  |  |  |  |  |
| hg_iwr_r14 | 279 | 0.993 | 2 | 0.93 | 0.405 | 50.3 | 32.5 | 0.564 | 1.1 | 1.77 | 0.0018 | 2.8e-05 | 0.00016 | 6e-06 | 0.18 | 0.3 |
214:    VMAX = lp("VMAX", 0.25)
```
