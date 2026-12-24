# T029: heatmaps for the no-dyn runs, same method as jazz T039b
Status: done
When: 2026-12-24 12:25 on silverbolt

## Done
- **Pre-check:** nothing was running (`run_campaign.sh status` idle; `pgrep roslaunch|il_eval|rosmaster|gzserver` in il_aditya found nothing). No sim was started, stopped or restarted.
- **Step 1, tracks:**
  - Concatenated `episodes_silverbolt_ff0_nodyn.csv` and `episodes_silverbolt_ff0_nodyn_v2v6.csv` (same header): 50 rows, v2-v11 × 5 episodes.
  - Ran jazz's `extract_tracks.py` (byte-identical copy) in il_aditya on the session roots `/root/il_data/ewan_nodyn_rec` (T025, v7 session) and `/root/il_data/ewan_nodyn_rec_v2v6` (T027, v2 session).
  - Output: `/root/share/ewan_nodyn_t029/tracks_nodyn.pkl` (6.9 MB). Log: `t029/log_extract.txt`, no empty ped frames.
- **Step 2, jazz `tracks.pkl`:** it is **not** on OneDrive. `gtonedrive:ewan_replicate_1222/analysis/heatmaps/` has the pngs, pdf, scripts and summary but no pkl; T039b kept it on jazz's local share.
  - **What I did instead:** the 4 source sessions T039b used are on OneDrive under `ewan_replicate_1222/{jazz,sunstreaker}/...`. I `rclone copy`'d only those 4 (~5.6 GB) to `~/il_share/ewan_nodyn_t029/t039b_sessions/` and re-ran the unchanged `extract_tracks.py` with jazz's `episodes.csv`.
  - The result is the same as jazz's: same log (episode, odom and ped-frame counts, empty-frame notes), same size (20948 KB). Running jazz's **unmodified** `plot_heatmaps.py` on it gives a `summary.csv` identical to jazz's, and all 20 PNGs are byte-identical to jazz's (`cmp`).
  - Merged `tracks.pkl` and `tracks_nodyn.pkl` into `tracks_all.pkl`: 200 episodes, 6 maps, no key overlap. All 6 maps are the same gru_learn grid (481×626, 0.05 m). Start, goal and scenario per stage agree across all 4 runs.
  - Merged the episodes and contacts CSVs of all 4 runs into `t029/episodes_all.csv` (200 rows) and `t029/contacts_all.csv` (43 rows: jazz 5, sun_ff03 15, sun_ff0 18, nodyn 5). Columns are the union of both headers.
- **Step 3, heatmaps:** `t029/plot_heatmaps_t029.py` contains the 2 requested changes (LABEL, PAIRS) plus **one more that was needed**: `"silverbolt_ff0_nodyn"` is added to the two hardcoded run tuples that build summary.csv (lines 77-78). Without it, summary.csv would have no nodyn rows and `legend_text()` would crash with a KeyError. The full diff is 4 lines plus a header comment.
  - Output: `t029/heatmaps/`, which has 20 PNGs (`jazz_ff0_vs_silverbolt_ff0_nodyn_v2..v11`, `sun_ff0_vs_silverbolt_ff0_nodyn_v2..v11`), `heatmaps.pdf` and `summary.csv`.
  - The jazz/sun rows in the new summary.csv are identical to T039b's.
- **Step 4, compact npz:** `t029/tracks_nodyn_compact.npz` is 178 KB. It has 50 keys `<stage>_ep<N>`, each a float32 array (T, 3) with columns `[robot_x, robot_y, min_ped_dist_m]` at 10 Hz (same time base as the pkl, reset+0.3 s .. end−0.02 s).
  - My first version used split keys (`_xy` / `_minped`). It was moved to `~/il_share/ewan_nodyn_t029/_discarded/`.
- **Step 5, upload:** `gtonedrive:ewan_replicate_1222/nodyn_global_planner/heatmaps/` now has `t029/` (29 files) and `tracks_nodyn.pkl`. `rclone check --size-only`: 0 differences for both.
- **Commit:** not done by me. Rule 4 says poll.sh commits and pushes, so `ops/silverbolt/t029/` and this report are left for it.

## Results
Taken from `t029/heatmaps/summary.csv`. Each cell is jazz_ff0 / sun_ff0 / **silverbolt_ff0_nodyn**, 5 episodes per stage, 50/50 goals for every run. Events are counted as events (episodes affected).

| stage | crowd events | boxed-in events | in crowd s/ep | time to goal s | contacts |
|---|---|---|---|---|---|
| v2 | 0 (0) / 0 (0) / **0 (0)** | 0 (0) / 0 (0) / **0 (0)** | 0.0 / 0.0 / **0.0** | 31.8 / 30.3 / **28.7** | 0 / 0 / **0** |
| v3 | 4 (3) / 5 (4) / **5 (3)** | 0 (0) / 1 (1) / **2 (2)** | 3.44 / 5.44 / **5.44** | 27.4 / 29.5 / **27.3** | 0 / 3 / **1** |
| v4 | 8 (4) / 9 (4) / **10 (4)** | 0 (0) / 1 (1) / **3 (2)** | 4.98 / 4.74 / **7.36** | 40.5 / 34.5 / **47.8** | 0 / 0 / **1** |
| v5 | 1 (1) / 3 (2) / **1 (1)** | 2 (2) / 1 (1) / **4 (4)** | 0.32 / 1.26 / **0.22** | 29.8 / 30.7 / **29.4** | 0 / 0 / **0** |
| v6 | 7 (4) / 5 (5) / **8 (5)** | 0 (0) / 0 (0) / **4 (2)** | 5.06 / 4.36 / **6.38** | 39.9 / 31.4 / **37.4** | 5 / 4 / **1** |
| v7 | 10 (5) / 19 (5) / **8 (4)** | 0 (0) / 1 (1) / **1 (1)** | 23.98 / 14.92 / **12.0** | 42.6 / 50.5 / **37.1** | 0 / 3 / **0** |
| v8 | 5 (4) / 0 (0) / **4 (4)** | 1 (1) / 0 (0) / **1 (1)** | 2.68 / 0.0 / **2.72** | 30.6 / 24.8 / **27.6** | 0 / 0 / **0** |
| v9 | 9 (5) / 9 (5) / **6 (5)** | 7 (4) / 1 (1) / **3 (3)** | 15.46 / 6.52 / **7.92** | 39.3 / 44.6 / **34.8** | 0 / 1 / **0** |
| v10 | 5 (4) / 4 (4) / **5 (5)** | 1 (1) / 0 (0) / **0 (0)** | 2.58 / 1.68 / **3.02** | 19.4 / 20.2 / **20.9** | 0 / 0 / **0** |
| v11 | 11 (5) / 11 (5) / **10 (5)** | 3 (3) / 6 (4) / **4 (3)** | 10.0 / 10.16 / **12.08** | 19.5 / 32.6 / **23.7** | 0 / 7 / **2** |
| **all** | 60 (35) / 65 (34) / **57 (36)** | 14 (11) / 11 (9) / **22 (18)** | 6.85 / 4.91 / **5.71** | 32.1 / 32.9 / **31.5** | 5 / 18 / **5** |

- **Crowd events and time in a crowd:** nodyn is in the same range as the other two runs. 57 events, against 60 for jazz and 65 for sun; 5.71 s per episode, between jazz (6.85) and sun (4.91).
- **Boxed-in events:** nodyn has the most, 22 events in 18 episodes, against 14 (11) for jazz and 11 (9) for sun. The extra events are spread across stages: v3-v6 have +2 to +4 each. With 5 episodes per stage this is noisy.
- **Contacts:** nodyn has 5, the same as jazz and fewer than sun's 18.
- **Time to goal:** about the same for all three (31.5 / 32.1 / 32.9 s). The largest per-stage difference is v4, where nodyn is slower (47.8 s against 40.5 and 34.5).
- Paths are in `~/il_share/ewan_nodyn_t029/`:
  - `tracks_nodyn.pkl`
  - `tracks.pkl`, a reproduction of T039b
  - `tracks_all.pkl`
  - `verify_t039b_out/`, the reproduction check
  - `t039b_sessions/`, the downloaded bags, 5.6 GB

## Problems / needs
- **Label overlap in the figures (cosmetic):** the long nodyn label requested by the task doesn't fit the T039b layout. The bottom legend line runs into the "contact / start / goal" legend, and right-panel annotation boxes for nodyn run past the panel edge (see `jazz_ff0_vs_silverbolt_ff0_nodyn_v7.png`). Because the task said "only change", I left it. A shorter label such as "silverbolt, ff 0, no-dyn GP" would fix it if you want.
- **Short `min_ped_dist` values at the start of the npz:** in 8 of 50 episodes the npz `min_ped_dist` is lower than the csv `min_ped_m` (down to 0.113 m, v5 ep3). These values come from the first 0.4 s of each track (steps 0-3): just after a reset the extractor pairs fresh odom with pre-reset ped positions. From step 4 on, the npz matches the csv within 0.032 m in all 50 episodes. jazz's `tracks.pkl` has the same behaviour because it uses the same script. Boxed-in and crowd events need ≥ 1 s, so they are not affected. **Drop steps 0-3 when you use the npz.**
- **Snap rclone and root-owned files:** snap rclone could not read root-owned files under `~/il_share` ("permission denied" even with mode 644). I uploaded a zaro-owned copy instead (`~/il_share/ewan_nodyn_t029/upload/tracks_nodyn.pkl`, identical by `cmp`). I also ran `chmod -R a+rX` on `/root/share/ewan_nodyn_t029` inside the container; that only touches our own output folder.
- **Suggestion:** upload the reproduced `tracks.pkl` to `gtonedrive:ewan_replicate_1222/analysis/heatmaps/` so later tasks don't need the 5.6 GB of bags again. I did not do this because the task didn't ask for it.
- Nothing needs a human.
