# T014: results table now (read-only)
Read-only, like T012. One table for every repeat_* folder under pedsim_vmax0.25_projop_off on this PC:
stage, model, valid, success, timeouts, any_contact, contacts/ep, closest median, time to goal, plus chunks run and chunks with exit -11.
For v7 (both models finished) also run, inside the container with output to /tmp only:
`il_eval_compare <plan> --out /tmp/t014_cmp` if it accepts a plan whose other stages are missing, and paste its v7 rows with p-values;
otherwise compute Fisher exact (success, any contact) and Mann-Whitney U (contacts/ep, closest, time) for v7 yourself and paste them.
