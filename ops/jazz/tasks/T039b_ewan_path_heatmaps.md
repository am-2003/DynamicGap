# T039b: path overlay + occupancy heatmaps for the Ewan-replication runs (like Aditya's reference figure)

Aditya wants figures in the style of a reference he shared: title "Do the paths differ? A vs B", a subtitle line with the
environment (map + scenario file + peds), ped speed, planner and episodes per condition, then
(1) **All paths overlaid**: every episode's robot path (thin, alpha ~0.25, one colour per condition) over a grey heatmap of
    pedestrian occupancy (time-averaged pedestrians per m^2 over all episodes of both conditions, Gaussian-smoothed ~0.4 m),
    start (white circle) and goal (star) marked, map walls drawn, colorbar "Pedestrian occupancy (time-averaged pedestrians
    per m^2)". Legend per condition: "<condition>: N contacts · boxed in E events (K episodes) · in a crowd X s per episode".
    Mark contact locations (robot position at each contact) with small red x.
(2) **Where each planner spends more time**: robot occupancy of condition B minus condition A (diverging blue/orange, symmetric
    limits, same smoothing), over the faint ped-occupancy background, with 2-3 short annotations at the largest differences
    (e.g. "A: ~1 s longer inside the crowd zone").
Definitions (print them in small grey text under the title, as in the reference): boxed in = 3+ peds within 1.5 m of the robot
and the widest angular opening between them < 180°; in a crowd = 8+ peds within 3 m with the same surround rule; events must
last >= 1 s, gaps < 1 s merged. Contact = ped centre <= 0.55 m (as T038).

Data: the three runs scored in T038 (episodes.csv/contacts.csv and the bags it used, jazz + downloaded sunstreaker sessions).
Figures (one per environment v2..v11, PNG at 150 dpi, about 1160 px wide, plus all in one `heatmaps.pdf`):
- A vs B = `jazz_ff0` vs `sun_ff0` (same force factor, different machine) — the main comparison;
- and `sun_ff03` vs `sun_ff0` (force factor 0.3 vs 0 on the same machine).
Also a short `summary.csv`: per run x environment, contacts, contact episodes, boxed-in events/episodes, in-crowd s per episode,
mean time to goal. Use matplotlib only (Agg); keep it CPU-light. Save to `ops/jazz/ewan_analysis/heatmaps/` (keep total
under ~15 MB), put the plotting script there, upload to `gtonedrive:ewan_replicate_1222/analysis/heatmaps/`.
Start no sim. Delete nothing. Runs before T040.
