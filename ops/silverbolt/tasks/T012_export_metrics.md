# Export per-episode metrics of the 0.25 / filter-off campaign (read-only + copy into the ops repo)
Read-only on the evals; copy only. For every `repeat_*` folder under `~/*il_share/evals/pedsim_vmax0.25_projop_off/`:
- copy its pooled per-episode table exactly as il_eval_compare reads it (all chunk*/**/metrics.csv concatenated,
  with columns `stage`, `model`, `chunk` added) to `~/ops_dynamicgap/ops/<this pc>/export_vmax025/<folder>.csv`.
  Keep every column and every row (including aborted/invalid ones); add a column `valid` = 1 if il_eval_compare counts it.
- copy every `comparison.md` under that out_root (one per campaign_* folder) to the same export folder, renamed `<campaign folder>_comparison.md`.
- write `crashes.csv`: stage, model, chunks run, chunks with exit -11 (from launch.log), episodes run, valid.
Total must stay under 5 MB; if not, drop columns that are lists/arrays and say which.
Report the file list, row counts per file, and the `valid` count per file (it must match the campaign's comparison.md episodes).
