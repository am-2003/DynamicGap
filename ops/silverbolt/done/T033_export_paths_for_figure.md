# T033: export compact path data for a heatmap figure
Status: done
When: 2026-12-24 13:50 on silverbolt

## Done
- Analysis only. No sim, uploads or deletions. Checked first: nothing was running in il_aditya.
- I wrote `t033/export_paths_t033.py` and ran it in il_aditya on `/root/share/ewan_nodyn_t029/tracks_all.pkl` and `contacts_all.csv`. Its output is in `~/il_share/ewan_nodyn_t033/`; I copied it to `ops/silverbolt/t033/paths_for_figure.npz` (cmp identical) together with `log_export.txt` and `README.md` (key layout).

## Results
- `paths_for_figure.npz`: 2.66 MB, 453 keys. 452 are float32 and 1 is uint8 (`map_grid`).
  - Paths stay at the native 10 Hz because the file is small enough without downsampling. There are 200 path keys, each with the first 4 samples dropped; every length equals the pkl length minus 4.
  - There are 200 contact keys holding 43 contacts in total, spread over 35 episodes; the other episodes have shape (0,2).
- **pedocc:** one 240×313 grid per stage, using T039b's `ped_occ` method (0.1 m bins, peds/m², σ 0.4 m), pooled over all 4 runs (20 episodes per stage).
  - I dropped samples 0-3 here too, for consistency. T039b kept them, but that is only 4 of about 300 frames per episode.
  - `pedocc_extent` = (0, 31.3, 0, 24.05). As in T039b, the y bins are 0.1002 m.
- **peds_snap:** I took the snapshot from the nodyn episode whose own first time within 1.5 m of a ped is closest to the median (chosen episode per stage is also in `peds_snap_meta__<stage>`). All snapshots have 50 peds.

  | stage | median t | nodyn episode |
  |---|---|---|
  | v2 | 0.70 s | ep0 |
  | v3 | 0.70 s | ep1 |
  | v4 | 0.70 s | ep0 |
  | v5 | 1.35 s | ep3 |
  | v6 | 0.70 s | ep0 |
  | v7 | 0.70 s | ep0 |
  | v8 | 0.70 s | ep1 |
  | v9 | 2.35 s | ep4 |
  | v10 | 0.70 s | ep0 |
  | v11 | 0.70 s | ep0 |

- **map:** `map_grid` is the gru_learn grid (481×626; 0 free, 100 occupied, 255 = unknown, from -1). `map_meta` = [0.05, 0, 0].
- **start / goal:** checked to be the same for all 20 episodes of each stage.

## Problems / needs
- **The "first within 1.5 m" rule mostly picks the start.** In the middle_start scenarios the robot spawns inside the crowd: in 8 of 10 stages, most of the 10 episodes already have a ped within 1.5 m at the first kept sample (t = 0.7 s). Example: v2 nodyn ep0 has ped30 at 1.34 m while the robot is still at the start.
  - So, apart from v5 and v9, `peds_snap` shows the crowd layout at the start.
  - If the figure should show the crowd the robot runs into later, a different trigger is needed, for example the first time within 1.0 m, or the first time within 1.5 m after the robot has been clear of peds. Changing the rule only means editing `NEAR` or the trigger in the script.
- Nothing needs a human.
