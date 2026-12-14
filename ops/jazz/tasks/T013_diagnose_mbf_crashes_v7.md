# T013: why does move_base_flex die in every hg_iwr_r14 chunk on v7? (read-only)

Read-only: start, stop, move or delete nothing; the campaign keeps running.
1. For repeat_v7_50ped_bottom_right_hg_iwr_r14 chunks 1-3 (and base_bc chunks 1 and 5 for comparison), find each
   chunk's launch/ROS logs (launch.log, ~/.ros/log for that run, mbf_costmap_nav stdout/stderr) and quote the
   lines around the crash time: exit code / signal, last planner messages, any exception or assertion.
2. Same crash signature every time? Same episode or scenario index each time (episodes.csv at the crash)?
3. Compare with silverbolt's known behaviour: the 0.5 campaign logs on jazz
   (`/root/share/evals/campaign_hg_iwr_generalization_pedsim_vmax0.5/` and repeat_* folders): how many chunks
   were cut short there, per model and stage.
4. Host: memory (`free -h`), `dmesg | tail -50` for OOM kills (no sudo; skip if not allowed), load average.
Report: crash table (chunk, time, signal/exit, last lines, episode), whether it is one cause, and whether it could
bias the comparison. Suggest a fix but do not apply it.
