# T038: one consistent per-episode table of the three Ewan-replication runs + a video clip of every contact

Aditya wants an analysis of the three DynamicGap runs on Ewan's 50ped_daniel (v2..v11, 5 eps each, vmax 0.25) and a clip of
each collision. Aditya authorised this task, including downloading from his OneDrive. Start no sim. Delete nothing.

Runs:
- `jazz_ff0`: jazz, pedsim T029 (force factor 0 really 0): `/root/il_data/ewan_replicate_1222` (daniel stages only).
- `sun_ff03`: sunstreaker, pedsim fallback (0 -> 0.3): v2 from `ewan_daniel_v2v11` (that session froze after v3 ep 0; keep
  only its v2 episodes, all 5 reached the goal) + v3..v11 from `ewan_daniel_v3v11`.
- `sun_ff0`: sunstreaker, pedsim patched to 0.0: `ewan_daniel_noncomp` (49 eps; v11 has 4 or 5).
Sunstreaker sessions were uploaded by Aditya to `gtonedrive:ewan_replicate_1222/sunstreaker/` (folders `ewan_daniel_v3v11`,
`ewan_daniel_noncomp`, `ewan_daniel_v2v11_partial`, plus his CSVs). Download them with
`rclone --config ~/aditya_rclone.conf copy gtonedrive:ewan_replicate_1222/sunstreaker ~/aditya_il_share/ewan_replicate_sunstreaker`
(copy only). If a folder is missing, do the rest and report which is missing.

1. **Score all three the same way** with the T016 contacts scorer (`ops/silverbolt/t016/score_positions_v2_contacts.py`,
   contact = robot-ped centre <= 0.55 m, >0.5 s apart). Sunstreaker bags were recorded with its own dynamic_gap (Dec 3 build);
   if il_bags can't read them, report the error. Write `ops/jazz/ewan_analysis/episodes.csv`: run, stage, episode, result,
   duration_s, contacts, contact_s, first_contact_s, speed_at_contact, min_ped_m, plus `contacts.csv` (one row per contact:
   run, stage, episode, t, ped id, min distance, robot speed, ped speed if available). Check your totals against Aditya's:
   jazz_ff0 5/50 contact episodes, sun_ff03 12/50, sun_ff0 13/49-50; explain any difference.
2. **Clips**: for every episode with a contact, render a top-down video from the bag (no RViz needed): matplotlib (Agg)
   frames piped to ffmpeg as rgb24, H.264 `-preset veryfast -crf 26`, 720 px wide, 20 fps at 1x sim time. Window: first
   contact - 6 s to last contact + 3 s (clamped to the episode). Draw: map bounds, robot (filled blue disc, its radius from the
   robot model) with a 3 s trail and a dashed 0.55 m circle, pedestrians (grey discs, radius from pedsim if available else
   0.225 m) with short trails, the contacting ped red while in contact, goal as a star; text: run, stage, episode, sim time,
   min ped distance, robot speed, "CONTACT" flash. Save as `ops/jazz/ewan_analysis/clips/<run>_<stage>_ep<NN>.mp4`; keep each
   under ~1.5 MB (lower crf/size if needed). Also one `contact_sheet.jpg` (a still at first contact for each clip, labelled).
   Put the renderer at `ops/jazz/ewan_analysis/render_contact_clip.py`.
3. Upload the clips + CSVs to `gtonedrive:ewan_replicate_1222/analysis/` (copy, verify sizes).

Report: per run and stage table (episodes, goals, contact episodes, total contact time, median min ped distance), the clip
list, anything odd (e.g. contacts in the first second = spawn overlap, contacts while the robot is stopped).
