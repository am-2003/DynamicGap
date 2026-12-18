# T016: where does plain DynamicGap collide? Survey several environments (silverbolt)

Approved by Aditya ("is there any environment in which dynamic gap has collisions? explore multiple different environments").
Plain DynamicGap only (no man_gap, no model). Rules: one sim at a time; don't delete files; record sessions; score
with the T015 scorer (`/root/il_data/tools/t015_score_positions_v2.py`, 0.55 m centre distance, contacts > 0.5 s apart).
For each phase write a short partial report into `~/ops_dynamicgap/ops/silverbolt/t016_partial.md` as soon as it is scored
(the poll loop pushes the folder), so Aditya gets results early. Do not restart a crashed launch; note it and move on.

Phase A (ped speed 0.25, current setting) — held-out eval scenarios, never run with plain DynamicGap before:
  sub-suite `il_dgap_hunt_eval.yaml` = stages il_eval_v3_50ped_bottom_left, il_eval_v7_50ped_bottom_right,
  il_eval_v10_50ped_bottom_right, il_eval_sg11_50ped, il_eval_sg5_35ped_shelves, il_eval_sg7_35ped_shelves
  copied from il_eval_heldout_v2.yaml with `episodes: 3` each (keep their seeds/timeouts).
Phase B (ped speed 0.25): il_crowd_v2 stages 100p_scatter_0/1 and 150p_scatter_0/1 (1 ep each; slow sim, ~15-50 min each).
  Skip 150p if phase A+B already exceed 3 h wall.
Phase C (ped speed 0.5): set `VMAX = lp("VMAX", 0.5)` in task_generator constants.py (keep a .bak), verify, then run
  il_crowd_v2_lowdens.yaml (50/75p, 4 stages) and phase A's suite again. AFTERWARDS restore 0.25 exactly from the .bak,
  verify with grep and md5 vs before, and say so in the report. Never leave it at 0.5.

Score each stage: outcome (goal / timeout / crash), time to goal, contacts, contact time, closest ped, collision-free.
Final report: one table per phase, per-environment collision counts, and which environments make DynamicGap collide
(with session path + episode + sim time of each contact so we can snapshot them).
