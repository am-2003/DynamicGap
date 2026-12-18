# T019: plain DynamicGap on il_crowd_v2, recorded on video, then scored

Approved by Aditya (he is away; run it unattended). Needs T018 done (il_crowd_v2 suite exists).
Rules: one sim at a time; don't delete files; don't touch anything else.

1. Wait until nothing runs (`docker exec il_aditya pgrep -af "roslaunch|il_eval|rviz"` empty twice, 1 min apart).
   If T017's run is still going, wait for it (poll every few minutes, up to 90 min); never stop it.
2. Video: do it exactly as for `/root/il_data/video_kept_v2` (record_view.sh, display :95 via Xvfb, 1400x1050,
   MODE `own` if the run's RViz can go to :95, else `second`). Output folder `/root/il_data/dgap_crowd_v2/video/`.
   Start the recorder so it catches the first stage; confirm `screen.mkv` grows in the first minute.
3. Launch plain DynamicGap (no man_gap, no model), detached, suite `il_crowd_v2.yaml`, `ped_vmax:=0.25`, recording the
   session the same way as T017 / dgap_baseline_kept_v2 so score_positions.py works; log
   `/root/il_data/il_crowd_v2_dgap_launch.log`, data under `/root/il_data/dgap_crowd_v2/`.
4. Wait for all 8 stages (≤ ~25 min). If the sim dies, note the stage and do not restart. Check the video stopped
   (`video_done`).
5. Score exactly like T017 (0.55 m contact): per stage outcome, time, contacts, contact time, closest ped,
   collision-free success; per ped count summary; sim speed at 150 peds.
6. Video deliverables:
   - `dgap_crowd_v2.mp4`: the screen recording re-encoded H.264 CRF 26 `-preset veryfast`, 1280 px wide, with a
     burned-in label per stage (stage name, peds, result) using the stage start/end times from the session; put it in
     `~/aditya_il_share/dgap_crowd_v2/`.
   - One still per stage (mid-episode, 960 px wide JPEG) into `~/ops_dynamicgap/ops/jazz/crowd_v2_stills/`, plus a
     20-30 s clip of the most crowded collision (or closest pass) as `highlight.mp4` (720 px wide, under 8 MB) in the same
     ops folder.
   - Upload `dgap_crowd_v2.mp4` with rclone copy to `gtonedrive:il_crowd_v2_dgap_2026-12-18/` (Aditya's own config,
     as before). Video only, no session data.
7. Make sure nothing is left running. Report: table, summary, sim speed, file list with sizes, OneDrive listing.
