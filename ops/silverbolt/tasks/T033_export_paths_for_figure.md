# T033 (silverbolt): export compact path data for a heatmap figure (analysis only, ~5 min)

No sim, no deletions, no uploads. From `/root/share/ewan_nodyn_t029/tracks_all.pkl` (T029) write ONE file
`ops/silverbolt/t033/paths_for_figure.npz` (must be < 20 MB; float32 / uint8; downsample to 5 Hz if needed):
- for every run in {jazz_ff0, sun_ff0, sun_ff03, silverbolt_ff0_nodyn} x stage v2..v11 x episode: robot xy array, key
  `path__<run>__<stage>__ep<N>` (drop the first 4 samples: T029 pre-reset artifact);
- `contact__<run>__<stage>__ep<N>`: robot xy at each contact start (from `t029/contacts_all.csv`), shape (k,2), may be empty;
- per stage: `pedocc__<stage>` = time-averaged pedestrian occupancy on a 0.1 m grid over the map extent, pooled over all
  runs' episodes (same as T039b's grey background), float32, plus `pedocc_extent` (xmin,xmax,ymin,ymax);
- per stage: `peds_snap__<stage>` = pedestrian xy at the median time (over that stage's jazz_ff0 + nodyn episodes) at which
  the robot first came within 1.5 m of any pedestrian, from one representative nodyn episode (say which), shape (n,2);
- `map_grid` (occupancy, uint8, the gru_learn map) + `map_meta` (res, ox, oy); `start__<stage>`, `goal__<stage>`.
Write a 10-line README in `ops/silverbolt/t033/` with the key layout. Report `ops/silverbolt/done/T033_export_paths_for_figure.md` (short).
