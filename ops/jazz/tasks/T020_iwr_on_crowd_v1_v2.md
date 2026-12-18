# T020: HG-IWR r14 on il_crowd_v1 and il_crowd_v2 (recorded), for comparison with DynamicGap

Approved by Aditya ("run a couple of iwr too"; he is away, run unattended). Runs after T019.
Rules: one sim at a time; don't delete files; don't touch anything else.

Model: `/root/il_data/models/aditya_ewan_hg_iwr_r14_seed0` (check its checksum is 5f37989ee5).
Same settings as everything else: ped_vmax 0.25, projection_operator false (check both before starting).

For each suite in order il_crowd_v1.yaml (16 stages), then il_crowd_v2.yaml (8 stages), one pass each:
1. Wait until nothing runs (as in T019).
2. Start the video recorder exactly as in T019, output `/root/il_data/iwr_crowd_<v1|v2>/video/`.
3. Run the model with `il_eval_model` (the way the eval campaign runs one model on one suite; 1 episode per stage),
   out dir `/root/il_data/iwr_crowd_<v1|v2>/`, so il_eval's metrics.csv is produced. If il_eval_model can't take a
   suite name directly, use whatever il_eval_repeat/il_eval_campaign do internally for one chunk.
4. If the sim dies, note the stage and go on to the next suite; do not restart.
5. Score: from metrics.csv per stage outcome, time, contacts, contact time, closest ped, collision-free success.
   Also run score_positions.py (0.55 m) on the same session so the numbers are directly comparable with T017/T019
   DynamicGap; report both if they differ.
6. Video: like T019 step 6 (labelled mp4 in `~/aditya_il_share/iwr_crowd_<v>/`, upload to
   `gtonedrive:il_crowd_<v>_iwr_2026-12-18/`, a still per stage and a highlight.mp4 under 8 MB in
   `~/ops_dynamicgap/ops/jazz/crowd_<v>_iwr_stills/`).

Report one comparison table per suite: stage | DynamicGap (from T017/T019) | HG-IWR — outcome, contacts, closest,
collision-free; and per ped count collision-free counts for both. Leave nothing running.
