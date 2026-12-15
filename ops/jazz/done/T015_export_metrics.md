# T015: Export per-episode metrics of the 0.25 / filter-off campaign
Status: done (one column-name deviation, the same one silverbolt made in T012; see Problems)
When: 2026-12-15 07:57 EST on jazz

## Done
- Nothing was running (`run_campaign.sh il_aditya status` → "nothing running"; no roslaunch/il_eval processes). No sim started. I only read and copied from the evals.
- Source: `~/aditya_il_share/evals/pedsim_vmax0.25_projop_off/` (shard 2/2: v7 and sg5, both models). It has 4 `repeat_*` folders and 1 `campaign_*` folder.
- Read `il_tools/il_eval_compare` in the container (md5 `63b58440…`) to see how it pools episodes: `sorted(glob(<repeat>/chunk*/<model>/metrics.csv))`. A row counts if `valid == "True"` and `result != "ABORTED"`.
- Pooled each repeat folder with the same glob and order into `ops/jazz/export_vmax025/<folder>.csv`. All 21 original columns and every row are kept. I added `model`, `chunk` and `valid_compare` (1 if il_eval_compare counts the row). These are the same conventions as silverbolt's T012, so the two exports can be concatenated directly.
- Copied `comparison.md` as `campaign_hg_iwr_generalization_pedsim_vmax0.25_projop_off_comparison.md`. I checked it with `cmp` and it is byte-identical to the original.
- Wrote `crashes.csv`. `chunks_run` counts chunk folders that have a launch.log. `chunks_exit_minus11` counts launch.logs containing `exit code -11`; every one of those is `[rto/move_base_flex-5] process has died … exit code -11`. `episodes_run` counts all metrics rows. `valid` is the number of rows with `valid_compare` = 1.
- I wrote the export script to `/tmp/t015/export.py`, outside the ops tree.

## Results
Total size is 124 KB, well under 5 MB, so no columns were dropped. metrics.csv has no list or array columns.

| file | rows | valid_compare=1 | comparison.md episodes |
|---|---|---|---|
| repeat_v7_50ped_bottom_right_base_bc.csv | 144 | 142 | 142 ✓ |
| repeat_v7_50ped_bottom_right_hg_iwr_r14.csv | 159 | 156 | 156 ✓ |
| repeat_sg5_35ped_shelves_base_bc.csv | 147 | 134 | 134 ✓ |
| repeat_sg5_35ped_shelves_hg_iwr_r14.csv | 131 | 114 | 114 ✓ |
| crashes.csv | 4 | – | – |
| campaign_hg_iwr_generalization_pedsim_vmax0.25_projop_off_comparison.md | – | – | – |

All valid counts match comparison.md. Pooled totals also match: base_bc 276 and hg_iwr_r14 270.

crashes.csv:
```
stage,model,chunks_run,chunks_exit_minus11,episodes_run,valid
il_eval_sg5_35ped_shelves,base_bc,16,13,147,134
il_eval_sg5_35ped_shelves,hg_iwr_r14,20,17,131,114
il_eval_v7_50ped_bottom_right,base_bc,6,2,144,142
il_eval_v7_50ped_bottom_right,hg_iwr_r14,7,3,159,156
```
- Excluded rows:
  - v7 base_bc: 2 TIMEOUT with valid=False.
  - v7 hg_iwr: 2 TIMEOUT and 1 ABORTED.
  - sg5 base_bc: 12 TIMEOUT and 1 ABORTED.
  - sg5 hg_iwr: 16 TIMEOUT and 1 ABORTED.
  - All excluded rows have `valid=False`, so in this data `valid_compare` is the same as `valid == "True"`.
- The `stage` column in metrics.csv matched the folder-derived stage on all rows (0 mismatches).
- Every chunk folder has both a launch.log and a metrics.csv. There are no `_retry` chunks on jazz.
- On the shelves map, move_base_flex crashed in 30 of 36 chunks. sg5 hg_iwr_r14 used all 20 chunks (10 + max_extra_chunks 10) and still ended at 114 valid episodes, below `min_valid: 130`.
- v3, v10 and sg7 have no repeat folders on jazz (they are in silverbolt's shard). comparison.md shows them as "no finished episodes yet".

## Problems / needs
- **Column names:** metrics.csv already has `stage` and `valid` (True/False) columns.
  - `stage`: I kept the original column instead of adding a duplicate.
  - `valid`: the new 0/1 flag is named `valid_compare` so the file doesn't have two `valid` columns. This matches silverbolt's T012. If a 0/1 column literally named `valid` is required, say so and I will rename (e.g. original → `valid_raw`).
- sg5 hg_iwr_r14 is under min_valid (114 < 130) because of the move_base_flex -11 crashes. A person should decide whether that is enough.
