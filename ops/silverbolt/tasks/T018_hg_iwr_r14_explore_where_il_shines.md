# T018: hg_iwr_r14 across our scenario suites, to find where imitation learning does well (no DynamicGap comparison)

Approved by Aditya: "find environments where imitation learning (bc) shines and note the moments where it does";
"go ahead and run testing when you've explored all the scenarios. Don't worry about comparing against DynamicGap yet."
Aditya: "the environments should not be laggy on the sim". So: only stages with at most 75 pedestrians (skip every 100p and 150p stage), and report the real-time factor (sim s / wall s) per stage; flag any stage below 0.5. Rules: one sim at a time; don't delete files; ped speed 0.25 / projection_operator
false (check first); don't restart crashes (note and continue with the next suite).

Model hg_iwr_r14: `/root/il_data/models/aditya_ewan_hg_iwr_r14_seed0` (checksum 5f37989ee5).
Suites (in this order, 1 episode per stage, as they are): il_kept_v2, il_dgap_fail_v2, il_snapshots_v2, il_crowd_v1 (stages ≤75 peds only; it ran stages 0-8 in T014 but scored with STATUS_COLLIDING, so rescore those sessions instead of rerunning them, and run nothing new from v1 (stages 0-7 are ≤75 peds)).
For each suite: run with the learned scorer through start_trials.launch directly (the way the HG-IWR eval launch passes the model, no
il_eval_model wall limit), record_il:=true, data under `/root/il_data/hg_iwr_r14_explore/<suite>/`, video recorded
(jazz: MODE own like T019; silverbolt: Xvfb :95 + software GL like T014).

Scoring (T016 scorer, 0.55 m, per-contact CSV), per stage: outcome, time to goal, contacts, contact s, closest ped,
collision-free success, max local crowd (most peds within 2.5 m of the robot at any moment).

"Moments where IL shines" = a stretch where the robot passes through a dense local crowd (≥ 5 peds within 2.5 m) and keeps
moving (speed > 0.2 m/s) with no contact, or a collision-free goal on a stage with max local crowd ≥ 5. For each moment:
suite, stage, t into the episode (start-end), peds nearby, robot speed, 1-line description, video timestamp.

Deliverables in `~/ops_dynamicgap/ops/silverbolt/il_explore_hg_iwr_r14/`: per-suite metrics + contacts + moments CSVs, a summary
table per suite (collision-free rate, mean contacts, time to goal), and up to 6 clips of the best moments
(≤ 15 s, 720 px, < 5 MB each). Full labelled videos to the share and `gtonedrive:il_where_il_shines_2026-12-19/` (video only).
Report: which suites/stage types the model does best on (collision-free rate, contacts), the moments list, sim speed.
