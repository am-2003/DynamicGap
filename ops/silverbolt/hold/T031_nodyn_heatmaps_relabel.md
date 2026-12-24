# T031 (silverbolt): re-plot T029 heatmaps with short labels (cosmetic, for Abdel)

Analysis only. In `ops/silverbolt/t029/plot_heatmaps_t029.py` (copy -> `ops/silverbolt/t031/plot_heatmaps_t031.py`) set
`LABEL["silverbolt_ff0_nodyn"] = "no-dyn global planner"`, `LABEL["jazz_ff0"] = "jazz"`, `LABEL["sun_ff0"] = "sunstreaker"`,
and fix the two layout problems you reported (bottom legend line overlapping the contact/start/goal legend; right-panel
annotation boxes past the panel edge: keep them inside the axes, e.g. clip_on / smaller font / place relative to axes).
Also add a third pair ("sun_ff03","silverbolt_ff0_nodyn") only if it costs nothing extra. Re-run on `tracks_all.pkl`
-> `ops/silverbolt/t031/heatmaps/`. Check every png by eye for overlaps/cut text before committing. Upload to
`gtonedrive:ewan_replicate_1222/nodyn_global_planner/heatmaps/t031/`. Also upload the reproduced `tracks.pkl` to
`gtonedrive:ewan_replicate_1222/analysis/heatmaps/` (your suggestion). Report `ops/silverbolt/done/T031_nodyn_heatmaps_relabel.md`.
