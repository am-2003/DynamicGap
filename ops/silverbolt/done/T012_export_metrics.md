# T012: Export per-episode metrics of the 0.25 / filter-off campaign
Status: done (one naming deviation, see Problems)
When: 2026-12-15 07:53 EST on silverbolt

## Done
- Read-only on `~/il_share/evals/pedsim_vmax0.25_projop_off/` (8 `repeat_*` folders, 2 `campaign_*` folders). No sim started; nothing in the evals was changed.
- Read `il_tools/il_eval_compare` in the container to copy how it pools episodes: `sorted(glob(<repeat>/chunk*/<model>/metrics.csv))`, so the `chunk05_retry*` folders are included. An episode counts if `valid == "True"` and `result != "ABORTED"`.
- Pooled each repeat folder with that same glob and order into `ops/silverbolt/export_vmax025/<folder>.csv`. Every original column and row is kept (21 columns). I added `model`, `chunk` (source chunk folder name, e.g. `chunk05_retry1797228915`) and `valid_compare` (1 if il_eval_compare counts the row, else 0).
- Copied both `comparison.md` files as `<campaign folder>_comparison.md`.
- Wrote `crashes.csv`. `chunks_run` = chunk folders with a launch.log, retries included. `chunks_exit_minus11` = launch.logs containing `exit code -11` (all of them are `move_base_flex`). `episodes_run` = all metrics rows. `valid` = rows counted by il_eval_compare.

## Results
Total size is 231 KB (well under 5 MB), so no columns were dropped. metrics.csv has no list or array columns.

| file | rows | valid_compare=1 | comparison.md episodes |
|---|---|---|---|
| repeat_sg11_50ped_base_bc.csv | 150 | 150 | 150 ✓ |
| repeat_sg11_50ped_hg_iwr_r14.csv | 170 | 169 | 169 ✓ |
| repeat_v3_50ped_bottom_left_base_bc.csv | 150 | 150 | 150 ✓ |
| repeat_v3_50ped_bottom_left_hg_iwr_r14.csv | 180 | 180 | 180 ✓ |
| repeat_v10_50ped_bottom_right_base_bc.csv | 150 | 150 | 150 ✓ |
| repeat_v10_50ped_bottom_right_hg_iwr_r14.csv | 150 | 150 | 150 ✓ |
| repeat_sg7_35ped_shelves_base_bc.csv | 139 | 133 | 133 ✓ |
| repeat_sg7_35ped_shelves_hg_iwr_r14.csv | 150 | 142 | 142 ✓ |
| crashes.csv | 8 | – | – |
| campaign_hg_iwr_generalization_pedsim_vmax0.25_projop_off_comparison.md | – | – | – |
| campaign_hg_iwr_generalization_pedsim_vmax0.25_projop_off_sg11_comparison.md | – | – | – |

All valid counts match comparison.md. Pooled: base_bc 433 and hg_iwr_r14 472 in the main campaign; 150 and 169 in sg11.

crashes.csv:
```
stage,model,chunks_run,chunks_exit_minus11,episodes_run,valid
il_eval_sg11_50ped,base_bc,5,0,150,150
il_eval_sg11_50ped,hg_iwr_r14,7,2,170,169
il_eval_sg7_35ped_shelves,base_bc,12,6,139,133
il_eval_sg7_35ped_shelves,hg_iwr_r14,14,8,150,142
il_eval_v10_50ped_bottom_right,base_bc,5,0,150,150
il_eval_v10_50ped_bottom_right,hg_iwr_r14,5,0,150,150
il_eval_v3_50ped_bottom_left,base_bc,5,0,150,150
il_eval_v3_50ped_bottom_left,hg_iwr_r14,7,1,180,180
```
- Excluded rows: sg11 hg_iwr 1, sg7 base_bc 6 (5 TIMEOUT with valid=False and 1 ABORTED), sg7 hg_iwr 8 (including 2 ABORTED). Every ABORTED row also has `valid=False`, so in this data `valid_compare` is the same as `valid == "True"`.
- Two chunks have a launch.log but no metrics.csv: `repeat_v3_..._hg_iwr_r14/chunk05` and `repeat_sg11_..._hg_iwr_r14/chunk05`. Both crashed with -11 and were rerun as `chunk05_retry*`. They are counted in `chunks_run` but add no episodes.
- v7 and sg5 have no repeat folders on silverbolt; comparison.md shows them as "no finished episodes yet".

## Problems / needs
- **Column names:** metrics.csv already has a `stage` column and a `valid` column (True/False).
  - `stage`: it matched the folder-derived stage on every row (0 mismatches), so I kept the one original column instead of adding a duplicate.
  - `valid`: the task asked for a new column with this name. To avoid two columns called `valid`, the new 0/1 flag is named `valid_compare`; the original `valid` column is unchanged. If the analysis expects a 0/1 `valid`, use `valid_compare`, or tell me to rename (e.g. original → `valid_raw`).
