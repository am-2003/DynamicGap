# T029 (silverbolt): heatmaps for the no-dyn runs, same method as jazz T039b

Aditya asked for the no-dynamic-agents (T025 + T027, run `silverbolt_ff0_nodyn`) path/occupancy heatmaps, comparable to
jazz T039b (`ops/jazz/ewan_analysis/heatmaps/`). Analysis only: do NOT start, stop or restart any sim run. Nothing is running
on silverbolt now; if something is, do only steps 1-2 with `nice -n 19` and say so. No deletions (move to `_discarded/`).

1. Tracks: run `ops/jazz/ewan_analysis/heatmaps/extract_tracks.py` (unchanged) inside il_aditya on
   `ops/silverbolt/ewan_nodyn/episodes_silverbolt_ff0_nodyn.csv` + `episodes_silverbolt_ff0_nodyn_v2v6.csv` (concatenate
   into one csv, 50 rows) with the T025/T027 session roots -> `/root/share/ewan_nodyn_t029/tracks_nodyn.pkl`.
2. Get jazz's T039b `tracks.pkl` (jazz_ff0, sun_ff0, sun_ff03) from `gtonedrive:ewan_replicate_1222/analysis/heatmaps/`
   (rclone with the OneDrive config only, never gdrive:). If it is not there, say so and do step 3 with nodyn only.
   Merge both pkls (episodes + maps dicts) -> `tracks_all.pkl`; merge episodes/contacts csvs of all four runs
   (jazz ones: `ops/jazz/ewan_analysis/episodes.csv`, `contacts.csv`).
3. Copy `plot_heatmaps.py` to `ops/silverbolt/t029/plot_heatmaps_t029.py`; only change: add
   `LABEL["silverbolt_ff0_nodyn"] = "silverbolt, ff 0, no dyn agents in global planner"` and
   `PAIRS = [("jazz_ff0","silverbolt_ff0_nodyn"), ("sun_ff0","silverbolt_ff0_nodyn")]`. Run it ->
   `ops/silverbolt/t029/heatmaps/` (pngs, heatmaps.pdf, summary.csv incl. the nodyn rows).
4. For my own analysis also write `ops/silverbolt/t029/tracks_nodyn_compact.npz` if < 15 MB: per episode (key
   `<stage>_ep<N>`) robot xy at 10 Hz (float32) and min ped distance per step; else skip and say so.
5. Upload `ops/silverbolt/t029/` + tracks_nodyn.pkl to `gtonedrive:ewan_replicate_1222/nodyn_global_planner/heatmaps/`
   (`rclone check --size-only`). Commit (am-2003, no Claude attribution) and report in `ops/silverbolt/done/T029_nodyn_heatmaps.md`
   with the summary.csv rows for nodyn vs jazz_ff0 vs sun_ff0 (crowd/boxed-in events, time in crowd, time to goal).
