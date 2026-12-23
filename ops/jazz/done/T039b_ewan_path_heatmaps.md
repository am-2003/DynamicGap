# T039b: path overlay + occupancy heatmaps for the Ewan-replication runs
Status: done
When: 2026-12-23 14:35–15:15 EST on jazz

## Done
1. **Checked nothing was running.** No rosmaster, gzserver or roslaunch in `il_aditya`. I started no sim.
   - Leftovers are still there: three `rviz_recording` processes and a 9-day-old `move_base_legacy_relay`. I left them alone.
2. **Extracted the tracks from the T038 bags** with `extract_tracks.py`, run once in the container under `nice`.
   - Sources: the same 4 sessions and the same episode windows as T038 `episodes.csv` (reset+0.3 s to end−0.02 s).
   - Output: robot and all-ped positions at 10 Hz, plus the `/map`, saved to `~/aditya_il_share/ewan_analysis_t039b/tracks.pkl` (21 MB, kept off the ops branch).
   - It took about 25 min, most of it on the sunstreaker v2v11_partial session (275k odom messages).
   - The first try crashed on an empty ped frame. I fixed that and reran.
3. **Plotted** with `plot_heatmaps.py` (matplotlib Agg + scipy `gaussian_filter`, about 1 min CPU).
   - 20 figures: 2 comparisons × v2..v11. Each is 1160×602 px at 150 dpi.
   - Also `heatmaps.pdf` (all 20 pages) and `summary.csv`.
   - I looked at the figures and fixed the layout: legend overlap, a subtitle that ran off the edge, and annotation collisions.
4. **Uploaded** with `rclone copy` to `gtonedrive:ewan_replicate_1222/analysis/heatmaps/`. `check --size-only` found 25/25 files matching.

## Results
- Files are in `ops/jazz/ewan_analysis/heatmaps/`, 5.4 MB in total:
  - `jazz_ff0_vs_sun_ff0_v{2..11}.png` (main comparison) and `sun_ff03_vs_sun_ff0_v{2..11}.png`;
  - `heatmaps.pdf`, `summary.csv`;
  - the scripts `extract_tracks.py` and `plot_heatmaps.py`, and `log_extract.txt`.
- **Figure contents.** Each figure follows the task's layout.
  - Header: title, environment subtitle (gru_learn, scenario json, 50 peds, vmax 0.25 m/s, DynamicGap, 5 episodes per condition) and the definitions in small grey text.
  - Left panel: paths at alpha 0.25 over grey ped occupancy (peds/m², σ 0.4 m). Contacts are red ×, start is a white circle, goal is a star.
  - Right panel: the B − A diverging map (s per m² per episode, symmetric limits) with up to 3 labels. Each label gives the integral over a 1.5 m disk around one of the largest differences, e.g. "jazz, ff 0: ~4.7 s longer here".
  - Footer: the per-condition legend lines and the mean time to goal.
- **The cross-check passes:** contact totals equal T038 (jazz_ff0 5, sun_ff03 15, sun_ff0 18). All 150 episodes reached the goal.

| run | contacts (eps) | boxed-in events (eps) | crowd events (eps) | in crowd s/ep | mean time to goal s |
|---|---|---|---|---|---|
| jazz_ff0 | 5 (5) | 14 (11) | 60 (35) | 6.85 | 32.1 |
| sun_ff03 | 15 (12) | 13 (11) | 61 (36) | 6.13 | 34.0 |
| sun_ff0 | 18 (13) | 11 (9) | 65 (34) | 4.91 | 32.9 |

- **Boxed-in and crowd exposure are about the same across the three runs.** More boxed-in or crowd time does not explain the extra contacts on sunstreaker.
- **v11 is where the routes differ most.**
  - jazz_ff0 goes south of the crowd: 0 contacts, 19.5 s to goal.
  - sun_ff0 goes north-west through it: 7 contacts, 32.6 s to goal, boxed in 6 times.
  - sun_ff03 takes the same north-west route as sun_ff0 (8 contacts).

## Problems / needs
- **There are no interior walls to draw.** gru_learn is an open 31.25 × 24 m room: the `/map` has occupied cells only on the border, and every scenario json has 0 static obstacles. The figures show the full map with its border, and the definitions line says so.
- **A few labels point at the start position.** That is real: the conditions spend different time near the start in the first seconds. Labels are placed automatically, so a few sit near the start marker.
- **Boxed-in and in-crowd are computed per 0.1 s frame** from ped centres, using the stated rule (widest angular gap between peds < 180°).
- **Ped-occupancy normalisation:** each frame counts all 50 peds. The first episode of sun_ff03 v3 and of sun_ff0 v2 has 2–3 empty ped frames at the start; these lower the average by under 1%.
- Nothing was deleted. Root-owned working files are only in `~/aditya_il_share/ewan_analysis_t039b/`.
