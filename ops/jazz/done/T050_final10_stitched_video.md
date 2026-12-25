# T050: stitched video of DynamicGap on the final 10-stage suite (no sim)
Status: done
When: 2026-12-24 20:27–20:34 EST on jazz

## Done
- **Sources:**
  - jazz: T049's full labelled video (`~/aditya_il_share/t049/upload_full/`, the same file as in `/root/il_data/t049_rec/full/`).
  - silverbolt: T040's full labelled video, fetched with `rclone copy` from `gtonedrive:amended_v6v11_1224/hard_1224/silverbolt/full/` into `~/aditya_il_share/t050/src_sb/`.
  - Both are 1280×960 at 20 fps with the overlays (banner, contact badges, purple plan, global-planner line) burned in, so the overlays are kept as they were.
- **Episode windows** (whole episode, from reset to the next begin):
  - jazz: taken from T049's `raw_episodes_events.csv` and `video_start_wall.txt`, the same way as `make_clips_t049.py`.
  - silverbolt: the raw events are not on OneDrive. The reset time was recovered from T040's `clips.csv` (clip start = first contact − 6 s, contact at reset + t/RTF). The end was set to reset + (end_sim − reset_sim)/RTF.
  - **Check:** in the source, nwstream ep2's banner appears at 393.3 s and is gone by 454.8 s. The computed window is 392.97–454.50 s (`t050/sb_boundary_check.jpg`).
- **Choosing the episode for each stage:** I took the shortest episode with a contact. pinned (jazz, 0/3) shows its closest pass instead. Where a stage had a much closer contact I preferred that one: boxedin ep1 (0.04 m), nwstream ep2 (0.04 m), boxedin_m1 ep2 (5 contacts).
- **Built** with `t050/make_t050.py`, run with python3/ffmpeg 4.2 in `il_aditya`; the host has no ffmpeg. Work dir: `~/aditya_il_share/t050/out/`.
  - Each episode has a 2.5 s title card: stage n/10, stage name, one-line description, tonight's contact eps/3 and PC, the episode shown and its result, the source, and the play speed.
  - Episodes longer than 45 s of video are played at 2×, and the card says so.
  - It ends with a 4 s card that has the requested text.
  - H.264, veryfast, 1280×960.
- **Two build bugs, both fixed before the final build:**
  - The trim was not applied to the input, so the 2× episodes came out with twice the footage.
  - The `fps` filter undid the speed-up.
  - The final file is 363 s long, and every 2× part has half the length of its source window.
- **Size:** CRF 23 gave 62.3 MB, so the final build is **CRF 27** at 1280 px wide.
  - It decodes without errors (`ffmpeg -f null`).
  - I checked frames of a title card, the end card, a contact badge and the silverbolt start.
- **Committed to ops:** `ops/jazz/t050/` holds `final10_dg_stitched.mp4`, `episodes_used_t050.csv`, `make_t050.py` and 3 check jpgs.
- **Uploaded** with `rclone copy` to `gtonedrive:amended_v6v11_1224/final10/`: the mp4, the csv and the script. `check`: 3 matching, 0 differences.

## Results
- **`final10_dg_stitched.mp4`:** 40,873,190 bytes (40.9 MB / 39.0 MiB, under the 45 MB limit), 363 s, 1280×960, H.264 High, CRF 27, md5 `b14ec959…`.

| # | stage | PC | ep | contact? | sim s | video s | shown | stage tonight |
|---|---|---|---|---|---|---|---|---|
| 1 | dean_clusters_6x4_tight_sp0.65_v7_nogroups | jazz | 0 | yes: 2 contacts, first 10.4 s, min 0.23 m | 22.0 | 28.2 | 1× 28 s | 3/3 |
| 2 | …_nogroups_m1 | silverbolt | 0 | yes: 3 contacts, first 12.1 s, min 0.27 m | 40.0 | 53.9 | 2× 27 s | 3/3 |
| 3 | col_headon_v6_1 | jazz | 0 | yes: 1 contact at 6.2 s, min 0.47 m | 8.0 | 13.3 | 1× 13 s | 2/3 |
| 4 | amended_1224_10_boxedin_bc4v3bc8 | jazz | 1 | yes: 1 contact at 28.6 s, min 0.04 m | 65.0 | 113.9 | 2× 57 s | 3/3 |
| 5 | amended_1224_9_pinned_v4bc7 | jazz | 2 | **no** (closest pass, 0.58 m) | 46.5 | 80.7 | 2× 40 s | 0/3 |
| 6 | amended_1224_5_nwstream_v11 | silverbolt | 2 | yes: 1 contact at 4.5 s, min 0.04 m | 36.0 | 61.5 | 2× 31 s | 3/3 |
| 7 | amended_1224_8_crossstream_v4bc7 | jazz | 1 | yes: 1 contact at 33.4 s, min 0.54 m | 39.5 | 68.2 | 2× 34 s | 1/3 |
| 8 | col_samedir_v11_1 | silverbolt | 0 | yes: 1 contact at 4.9 s, min 0.40 m | 8.5 | 14.5 | 1× 15 s | 2/3 |
| 9 | amended_1224_10_boxedin_bc4v3bc8_m1 | silverbolt | 2 | yes: 5 contacts, first 4.8 s, min 0.46 m | 61.5 | 110.2 | 2× 55 s | 2/3 |
| 10 | amended_1224_9_pinned_v4bc7_m1 | silverbolt | 0 | yes: 2 contacts, first 31.4 s, min 0.48 m | 37.5 | 65.8 | 2× 33 s | 2/3 |

- All episodes ended in GOAL. The per-stage counts add up to 21/30, which matches the end card.

## Problems / needs
- No blockers.
- **Card descriptions:** the one-line descriptions for samedir, boxedin and pinned are my own short summaries, taken from the T045/T046 notes rather than from Aditya. Worth a glance.
- **Left behind** (new files only):
  - `~/aditya_il_share/t050/` holds the silverbolt source copy (174 MB, duplicates OneDrive), copies of the input CSVs, the script, and `out/` (root-owned intermediates and check frames).
  - `_discarded/in_sb_empty` is an empty staging dir.
- The CRF 23 build was overwritten in `out/` by the CRF 27 build. Both are intermediates of this task.
