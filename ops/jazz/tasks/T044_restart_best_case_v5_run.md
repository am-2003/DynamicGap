# T044: restart T043's run (Aditya stopped it at 11:31) and finish it

T043 set everything up and started the best_case_v5 run at 11:21 (its report is INTERIM). Aditya clicked the desk RViz
window, the run looked stalled, and he stopped the agent and the sim by hand at ~11:31. Restart it. Aditya authorised it.

1. Make sure nothing is left: sim, record_view, ffmpeg, il_score_labels, labels_keeper, t041_watchdog (these run as root
   in the container), stale rviz on :95. Move `/root/il_data/bestcase_nodyn_rec` (attempt 1) to
   `/root/il_data/_discarded/t043_attempt1_stopped_by_hand/` (move, not delete). Say whether attempt 1 really was stalled
   (last episodes.csv rows, mbf alive?, clock advancing at the end of the launch log).
2. Re-check T043's setup is still in place (costmap file 41b5849 md5, shadow_labels_local build, rviz, model md5).
3. Run again exactly as T043 (all 10 stages, 5 eps, same launch/helpers/checks/recording rules), start-up checks incl. a
   new `ops/jazz/t044/recording_check.jpg`. Then do T043's post-run steps: scoring (run name `jazz_bestcase_nodyn`), clips,
   full video, upload to `gtonedrive:best_case_MGS_scenarios_1221_v5/dg_nodyn_labels/jazz/`, settings diff vs silverbolt T027
   if its parity file exists. Update `ops/jazz/done/T043_best_case_v5_dg_nodyn_labels.md`'s status line to point here.
The desk RViz on :1 is for watching only; if it is closed or panned by a person, that does not affect the recorded run.
