# T038: one consistent per-episode table of the three Ewan-replication runs + a video clip of every contact
Status: done
When: 2026-12-23 11:46–13:05 EST on jazz

## Done
1. **Downloaded the sunstreaker sessions.**
   - Command: `rclone copy gtonedrive:ewan_replicate_1222/sunstreaker ~/aditya_il_share/ewan_replicate_sunstreaker`.
   - 149 files, 4.668 GiB. `rclone check --size-only` found 0 differences.
   - All three folders were there: `ewan_daniel_v3v11`, `ewan_daniel_noncomp` and `ewan_daniel_v2v11_partial`, plus Aditya's CSVs.
   - Before starting I checked that nothing was running in `il_aditya`. I started no sim.
2. **Scored all three runs the same way** with `ops/jazz/ewan_analysis/score_t038.py`.
   - This is the T016 scorer's contact and result logic, unchanged: contact = ped centre ≤ 0.55 m, contacts > 0.5 s apart, samples from reset+0.3 s to end−0.02 s, GOAL if the final odom is within 1.1 m of the goal.
   - It adds ped id, robot speed (odom twist) and ped speed (pedsim twist) for each contact.
   - il_bags reads the sunstreaker bags (Dec 3 build) without trouble. Their `PedsimAgentsDataframe` md5 is c051cf49…, the same as jazz.
   - Every bag prints one harmless warning: `Characters replaced when decoding message pedsim_msgs/PedsimAgentsDataframe … byte 0xff`. It comes from a spare string field; ids, poses and twists decode correctly.
   - Sessions used:
     - jazz_ff0: `/root/il_data/ewan_replicate_1222/.../dgap_26-12-22_20-36-14_ewan_50ped_daniel_v2`, `daniel` stages only (50 eps).
     - sun_ff03 v2: `ewan_daniel_v2v11_partial/.../dgap_26-12-22_23-21-46_ewan_50ped_daniel_v2`, episodes 0–4 only.
     - sun_ff03 v3–v11: `ewan_daniel_v3v11/.../dgap_26-12-23_08-52-03_ewan_50ped_daniel_v3` (45 eps).
     - sun_ff0: `ewan_daniel_noncomp/.../dgap_26-12-23_10-22-09_ewan_50ped_daniel_v2`.
   - The `episode` column is the index within the stage (0–4). `session` and `session_episode` let you trace each row back to the bag.
3. **Cross-checked the scores three ways.** All of them agree.
   - I also ran the unchanged T016 script on every session (`crosscheck/t016_*.csv`). Contacts, results and min ped distance are identical on all 145 episodes.
   - The results also match Aditya's CSVs row by row (`ewan_daniel_sunstreaker_v3v11.csv`, `_noncomp.csv`, the v2 rows of `ewan_daniel_sunstreaker.csv`).
4. **Rendered 30 clips** (one per contact episode) with `render_contact_clip.py`.
   - Format as specified: matplotlib Agg piped to ffmpeg, libx264 veryfast crf 26, 720×540, 20 fps at 1× sim time.
   - Window: first contact −6 s to last contact +3 s, clamped to the episode.
   - Content: a fixed crop around the robot's path plus an inset overview of the whole map, map occupancy and bounds, goal star.
   - Robot: blue disc, r = 0.225 m from params.yaml, 3 s trail, dashed 0.55 m circle.
   - Peds: grey discs, r = 0.225 m, 1 s trails. A ped turns red while within 0.55 m. "CONTACT" flashes at 2 Hz.
   - Text overlay: run, stage, episode, t and sim time, min ped distance, robot speed.
   - Also `contact_sheet.jpg`: one still at first contact per clip, labelled.
5. **Uploaded** with `rclone copy` to `gtonedrive:ewan_replicate_1222/analysis/`.
   - Contents: clips/, episodes.csv, contacts.csv, contact_sheet.jpg, crosscheck/ and the scripts.
   - `rclone check --size-only`: 46/46 files match, 8.379 MiB.

## Results
Files are in `ops/jazz/ewan_analysis/`: `episodes.csv`, `contacts.csv`, `clips/*.mp4`, `contact_sheet.jpg`, `render_contact_clip.py`, `score_t038.py`, `crosscheck/`. Working copies are in `~/aditya_il_share/ewan_analysis_t038/`.

**Totals match Aditya's exactly:** jazz_ff0 5/50, sun_ff03 12/50, sun_ff0 13/50. Every episode reached the goal: 150/150.

| run | stage | eps | goals | contact eps | contacts | contact time s | median min ped m |
|---|---|---|---|---|---|---|---|
| jazz_ff0 | v2 | 5 | 5 | 0 | 0 | 0.00 | 0.895 |
| jazz_ff0 | v3 | 5 | 5 | 0 | 0 | 0.00 | 0.788 |
| jazz_ff0 | v4 | 5 | 5 | 0 | 0 | 0.00 | 0.955 |
| jazz_ff0 | v5 | 5 | 5 | 0 | 0 | 0.00 | 0.830 |
| jazz_ff0 | v6 | 5 | 5 | 5 | 5 | 1.26 | 0.526 |
| jazz_ff0 | v7 | 5 | 5 | 0 | 0 | 0.00 | 0.635 |
| jazz_ff0 | v8 | 5 | 5 | 0 | 0 | 0.00 | 0.689 |
| jazz_ff0 | v9 | 5 | 5 | 0 | 0 | 0.00 | 0.682 |
| jazz_ff0 | v10 | 5 | 5 | 0 | 0 | 0.00 | 0.805 |
| jazz_ff0 | v11 | 5 | 5 | 0 | 0 | 0.00 | 0.793 |
| **jazz_ff0** | **all** | **50** | **50** | **5** | **5** | **1.26** | **0.765** |
| sun_ff03 | v2 | 5 | 5 | 0 | 0 | 0.00 | 0.988 |
| sun_ff03 | v3 | 5 | 5 | 1 | 1 | 0.28 | 0.819 |
| sun_ff03 | v4 | 5 | 5 | 1 | 1 | 0.46 | 0.645 |
| sun_ff03 | v5 | 5 | 5 | 1 | 1 | 0.48 | 0.815 |
| sun_ff03 | v6 | 5 | 5 | 1 | 1 | 0.45 | 0.678 |
| sun_ff03 | v7 | 5 | 5 | 2 | 2 | 0.39 | 0.558 |
| sun_ff03 | v8 | 5 | 5 | 1 | 1 | 0.35 | 0.807 |
| sun_ff03 | v9 | 5 | 5 | 0 | 0 | 0.00 | 0.757 |
| sun_ff03 | v10 | 5 | 5 | 0 | 0 | 0.00 | 0.894 |
| sun_ff03 | v11 | 5 | 5 | 5 | 8 | 14.78 | 0.367 |
| **sun_ff03** | **all** | **50** | **50** | **12** | **15** | **17.19** | **0.707** |
| sun_ff0 | v2 | 5 | 5 | 0 | 0 | 0.00 | 0.803 |
| sun_ff0 | v3 | 5 | 5 | 2 | 3 | 0.97 | 0.617 |
| sun_ff0 | v4 | 5 | 5 | 0 | 0 | 0.00 | 0.678 |
| sun_ff0 | v5 | 5 | 5 | 0 | 0 | 0.00 | 0.765 |
| sun_ff0 | v6 | 5 | 5 | 4 | 4 | 1.72 | 0.499 |
| sun_ff0 | v7 | 5 | 5 | 2 | 3 | 2.15 | 0.610 |
| sun_ff0 | v8 | 5 | 5 | 0 | 0 | 0.00 | 0.853 |
| sun_ff0 | v9 | 5 | 5 | 1 | 1 | 0.27 | 0.618 |
| sun_ff0 | v10 | 5 | 5 | 0 | 0 | 0.00 | 0.885 |
| sun_ff0 | v11 | 5 | 5 | 4 | 7 | 4.68 | 0.454 |
| **sun_ff0** | **all** | **50** | **50** | **13** | **18** | **9.79** | **0.679** |

**Clips** (30, `clips/<run>_<stage>_epNN.mp4`): 138–616 KB each, all under the 1.5 MB limit, 8.0 MB in total.
- jazz_ff0: v6 ep00–ep04.
- sun_ff03: v3 ep01, v4 ep00, v5 ep02, v6 ep01, v7 ep02, v7 ep03, v8 ep04, v11 ep00–ep04.
- sun_ff0: v3 ep03, v3 ep04, v6 ep00, v6 ep02, v6 ep03, v6 ep04, v7 ep03, v7 ep04, v9 ep04, v11 ep01–ep04.
- Most clips are about 9.3 s. Episodes with several contacts are longer, up to 24.7 s (sun_ff0 v11 ep04).

## Problems / needs
- **sun_ff0 has 50 episodes, not 49.** v11 has all 5.
  - The last one (session ep 49) has no following reset, so it ends at the end of the recording.
  - It still scores GOAL: its final odom is 0.85 m from the goal. Aditya's CSV says the same.
- **The v2v11_partial session goes on past the freeze.**
  - `dgap_26-12-22_23-21-46` holds 50 resets. After v3 ep 0, all 44 episodes are 121 s TIMEOUTs, and 22 of them have contacts.
  - As the task said, I kept only its v2 episodes 0–4: all GOAL, 0 contacts.
  - Scored whole, that session gives 27 contact episodes, the same as Aditya's `ewan_daniel_sunstreaker.csv` (in `crosscheck/`). Don't use that number.
- **No spawn-overlap contacts and no contacts while stopped.**
  - The earliest contact is at t = 5.86 s (sun_ff0 v6 ep00).
  - Robot speed at every contact is ≥ 0.27 m/s, and mostly 0.5–0.75 m/s, i.e. the robot is driving into the contact.
  - Ped speed at contact is 0.17 m/s (0.17–0.23) in every case. The peds keep walking at their normal pace in all three runs, ff 0.3 included; I saw no dodging.
- **v11 is the main source of extra contacts on sunstreaker.**
  - sun_ff03 v11: all 5 episodes have contact, 14.8 s of contact time in total. In 4 of the 5 it is agent26 at t ≈ 15–17 s, lasting up to 3.2 s with a minimum of 0.31 m.
  - sun_ff0 v11: 4 of 5 episodes.
  - jazz has 0 contacts on v11. That is the biggest difference between the PCs.
  - v6 is the one stage where all three runs have contacts.
- **Deepest contact:** sun_ff0 v7 ep04 contact 2, 0.233 m, 1.41 s, agent32 with agent43 also inside 0.55 m.
- **Rendering caveats.**
  - The ped radius is drawn at 0.225 m. Pedsim's per-agent radius is not in the bag (its force-model radius is 0.4 in `agent.cpp`).
  - The flashing CONTACT tag is off in a few contact-sheet stills because the still fell on the off phase; the red ped still marks the contact.
- Nothing was deleted. No sim was started. Root-owned outputs went only to `~/aditya_il_share/ewan_analysis_t038/`; the source data was not touched.
