# T019: plain DynamicGap on il_crowd_v2, recorded on video, then scored
Status: done
When: 2026-12-18 17:19–19:00 EST on jazz

## Done
- 17:19: nothing was running (`pgrep roslaunch|il_eval|rviz` was empty, and the campaign status was idle). T017's sim had already ended.
  Its scoring was killed when the T017 agent timed out, so there is no `metrics_positions.csv` in `/root/il_data/dgap_crowd_v1`.
- Video setup was the same as for video_kept_v2. I started `Xvfb :95 -screen 0 1400x1050x24` in the container, and a copy of `record_view.sh` was in
  `/root/il_data/dgap_crowd_v2/video/`, started with MODE **`own`**. The run was launched with `DISPLAY=:95 IL_SOFTWARE_GL=1`, so the run's own RViz
  went to :95 (confirmed with `xwininfo` and a grabbed frame). The recorder started before the launch and caught stage 1. `screen.mkv` was 20 MB after about 1.5 min.
- 17:20: launched plain DynamicGap, detached (no man_gap, no model):
  `roslaunch arena_bringup start_trials.launch tm_modules:=benchmark benchmark_suite:=il_crowd_v2.yaml ped_vmax:=0.25 record_il:=true il_data_root:=/root/il_data/dgap_crowd_v2 il_operator:=dynamicgap_auto`
  Its log is `/root/il_data/il_crowd_v2_dgap_launch.log`. This is the same recording arguments as T017, and params show `man_gap: false` and `ped_vmax: 0.25`.
- 18:19: all 8 stages finished and the launch shut itself down normally. The only "REQUIRED process [master] has died" lines are the usual
  hand-off to the `benchmark_resume` relaunch and the final shutdown, both exit -15. Nothing died during the stages.
  `video_done` was written, and I then stopped the Xvfb I had started.
  - The run took about 59 min, not about 25 min, because the 150-ped stages run slowly (see sim speed below).
- Scoring used the T017 method (0.55 m centre-distance contact, contacts separated by >0.5 s). The script is `ops/jazz/dgap_crowd_v2/score_positions.py`, the T017 script with v2 paths and stage wall start/end times added.
  It took 22 min on 3.2 GB of bags.
- Video deliverables were made with `ops/jazz/dgap_crowd_v2/make_video.py`, run in the container. Labels come from the session's reset and begin wall times, measured from `video_start_wall.txt`.
- I uploaded the video with `rclone copy` to `gtonedrive:il_crowd_v2_dgap_2026-12-18/` (rc=0).
- At the end nothing is running: roslaunch, il_eval, rviz, Xvfb, ffmpeg and the recorder are all gone, and the campaign status shows nothing active. `Pedsim.VMAX` is still 0.25 (constants.py:214).

## Results
| stage | peds | result | time s (sim) | contacts | contact s | closest ped m | min scan m | CF success | RTF |
|---|---|---|---|---|---|---|---|---|---|
| 050p_scatter_0 | 50 | GOAL | 18.0 | 0 | 0 | 1.103 | 0.801 | yes | 0.58 |
| 050p_scatter_1 | 50 | GOAL | 20.0 | 0 | 0 | 0.956 | 0.655 | yes | 0.59 |
| 075p_scatter_0 | 75 | GOAL | 40.0 | 0 | 0 | 0.843 | 0.546 | yes | 0.30 |
| 075p_scatter_1 | 75 | GOAL | 46.5 | 0 | 0 | 0.583 | 0.287 | yes | 0.30 |
| 100p_scatter_0 | 100 | GOAL | 73.0 | 2 | 0.66 | 0.491 | 0.202 | no | 0.18 |
| 100p_scatter_1 | 100 | GOAL | 67.5 | 2 | 1.11 | 0.402 | 0.116 | no | 0.18 |
| 150p_scatter_0 | 150 | GOAL | 129.5 | 25 | 17.18 | 0.012 | 0.000 | no | 0.08 |
| 150p_scatter_1 | 150 | GOAL | 66.0 | 23 | 15.13 | 0.060 | 0.001 | no | 0.08* |

\* There is no next reset after the last stage, so I computed this RTF from its reset → end wall times: 66.0 sim s over 801.7 wall s.

- Collision-free successes by crowd size: **50 peds 2/2, 75 peds 2/2, 100 peds 0/2, 150 peds 0/2.**
  DynamicGap reached the goal in all 8 stages, and none timed out. Every stage spawned all of its peds, no peds got stuck, there were no spawn overlaps, and the closest ped at spawn was ≥2.3 m.
  Contacts start at 100 peds. At 150 peds the robot is in contact for 15–17 s, and the closest-ped distances of about 0.0–0.06 m mean peds pass through the robot.
- **Sim speed at 150 peds is RTF about 0.08 for both stages** (150p_0: 129.5 sim s in 1577 wall s). It is 0.18 at 100 peds, 0.30 at 75 and about 0.58 at 50.
- Session: `/root/il_data/dgap_crowd_v2/il_gap_selection/dgap_26-12-18_16-20-15_il_crowd_v2_050p_scatter_0/` (session_0.bag 2.1 GB, session_1.bag 1.0 GB).
  `2026-12-18_16-20-12` is the usual startup stub. Metrics are in `/root/il_data/dgap_crowd_v2/metrics_positions.csv`, with copies in `ops/jazz/dgap_crowd_v2/` and `~/aditya_il_share/dgap_crowd_v2/`.
- Files:
  - `/root/il_data/dgap_crowd_v2/video/screen.mkv`: 770 MB, 59:09, 1400x1050 (the raw recording, kept).
  - `~/aditya_il_share/dgap_crowd_v2/dgap_crowd_v2.mp4`: 289,735,197 B (276 MB), H.264 1280x960, CRF 26 veryfast, 59:09.
    The burned-in label shows stage, peds and result, e.g. "il_crowd_v2_150p_scatter_0 | 150 peds | GOAL, 25 contact(s)".
    Stage times in the video: 050p_0 0:06, 050p_1 0:38, 075p_0 1:12, 075p_1 3:26, 100p_0 6:03, 100p_1 12:53, 150p_0 19:14, 150p_1 45:31, end 58:53.
  - `ops/jazz/crowd_v2_stills/`: 8 mid-episode JPEGs, 960 px wide (58–78 KB each, 551 KB total).
  - `ops/jazz/crowd_v2_stills/highlight.mp4`: 660 KB, 720x540, 25 s, from 150p_scatter_0 around its first contact (video 19:50–20:15).
    I picked 150p_scatter_0 because it is the most crowded stage with contacts and has the closest pass, 0.012 m.
  - The total size of `/root/il_data/dgap_crowd_v2` is 3.7 GB.
- OneDrive (`rclone ls gtonedrive:il_crowd_v2_dgap_2026-12-18/`):
  `289735197 dgap_crowd_v2.mp4`

## Problems / needs
- No errors.
- The run took about 1 h instead of about 25 min. The 150-ped stages run at RTF 0.08: 26 and 13 min wall.
- T017's dgap_crowd_v1 was never scored, because its scoring was killed at the agent timeout. Scoring that run's 6 GB of bags would take about 40 min, so it should be its own task.
- I also put `metrics_positions.csv` next to the mp4 in `~/aditya_il_share/dgap_crowd_v2/`, but did not upload it to OneDrive.
