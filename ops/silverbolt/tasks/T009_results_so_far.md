# Results so far for the 0.25 / filter-off campaign (read-only)

Read-only: start, stop, move or delete nothing.
For every folder `~/*il_share/evals/pedsim_vmax0.25_projop_off/repeat_*` on this PC:
- the last `so far:` or `TOTALS` line of its `repeat.log` (full JSON)
- if it has finished chunks, run inside the container (read-only, writes to /tmp only):
  `il_eval_compare` is for whole plans, so instead give per folder: valid episodes, success rate,
  timeouts, episodes with any contact, contacts per episode, median closest distance, mean time to goal,
  computed from the chunks' metrics.csv files (pool all chunk*/*/metrics.csv, drop aborted episodes the
  same way il_eval_repeat's totals do).
Also `tail -3 ~/switch_to_shard1of2.log` if that file exists.
Report one table: stage, model, valid, success, timeouts, any_contact, contacts/ep, closest median, time to goal.
