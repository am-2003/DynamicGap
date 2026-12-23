# T040: re-run DynamicGap on Ewan's v6 and v11 WITH screen recording, cut labelled clips of every contact

Aditya wants clips that look like the actual sim (RViz), so screen recording must be on. Run after T039 (if T039 is still
running when you start, wait for it; poll up to 90 min). Aditya authorised starting this sim.

1. Suite `ewan_daniel_v6v11_rec.yaml` (new file, refuse to overwrite): the v6 and v11 stages of `ewan_replicate_1222.yaml`
   (`0_50ped_middle_start_v6.json`, `0_50ped_middle_start_v11.json`), 10 episodes each. Same settings as T035 (pedsim T029
   patch = force factor 0 really 0, vmax 0.25, projection_operator false, dynamic_gap mgs_bc).
2. **Recording ON, checked before you leave it running**: start Xvfb :95 if not running (1400x1050x24), then the launch the
   T035 way with `record_il:=true il_data_root:=/root/il_data/ewan_v6v11_rec il_operator:=dynamicgap_auto`, and
   `bash /root/il_data/video_kept_v2/record_view.sh /root/il_data/ewan_v6v11_rec/video second` alongside (as in T019/T023).
   Within 2 min confirm: `screen.mkv` exists and is growing, `video_start_wall.txt` written, and a still grabbed from it
   (`ffmpeg -sseof -1 -i screen.mkv -frames:v 1`) shows RViz with the robot and pedestrians (not black). Put that still in
   `ops/jazz/t040/recording_check.jpg`. If any check fails, stop the run, report, don't leave it running unrecorded.
3. When the run ends: score with `ops/jazz/ewan_analysis/score_t038.py` (same rule: ped centre <= 0.55 m). For every contact
   episode cut a clip from screen.mkv (12 s centred on the first contact: -6 s to +6 s, extend to cover the whole contact but cap at 15 s; wall time mapped as in
   `ops/jazz/dgap_crowd_v2/make_video.py`), H.264 veryfast crf 26, 1280 wide, with a text overlay:
   "jazz | DynamicGap | pedsim ff 0 | 50ped_daniel v6 (0_50ped_middle_start_v6) | episode N | CONTACT at t=...".
   Also one full labelled video of the whole run. Save clips to `ops/jazz/ewan_v6v11_rec/clips/` (each < 3 MB) and upload
   everything to `gtonedrive:ewan_replicate_1222/rerun_v6v11_recorded/`.
Report the per-stage table (episodes, goals, contact episodes) and the clip list. Delete nothing.
