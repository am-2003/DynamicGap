# T017: hg_iwr_r14 on the 150-ped scatter crowd (where DynamicGap collides / gets stuck), recorded, scored

Approved by Aditya ("find environments where imitation learning (bc) shines and note the moments where it does").
So far the only place a learned model looked better than plain DynamicGap is il_crowd_v2 at 150 peds:
DynamicGap there: 150p_scatter_0 goal 64.5-129.5 s with 12-25 contacts; 150p_scatter_1 23 contacts (jazz) or
TIMEOUT stuck 6.4 m from goal with 65 contacts (silverbolt T016). HG-IWR (T014) 150p_scatter_0 goal 41 s, 12 contacts,
but its 150p_scatter_1 run was cut off by il_eval_model's wall limit. This task gets full, comparable runs.
Rules: one sim at a time; don't delete files; ped speed 0.25 / projection_operator false (check both first).

1. Model hg_iwr_r14: `/root/il_data/models/aditya_ewan_hg_iwr_r14_seed0` (checksum 5f37989ee5).
2. Suite `il_dgap_hunt_crowd150.yaml` (150p_scatter_0 and _1, 1 ep each; copy it from silverbolt T016's text if missing:
   the two stage blocks of il_crowd_v2.yaml unchanged). Run it with the learned scorer via start_trials.launch directly
   (NOT il_eval_model, whose wall-clock limit cuts slow sims): same args as the HG-IWR eval launch uses for the model
   (learned_gap_scorer + model path), `record_il:=true`, data under `/root/il_data/hg_iwr_r14_crowd150/`, detached.
   Expect ~25-50 min wall per stage (RTF 0.08). Do not restart a crash; note it.
3. Video: record it (jazz: MODE own like T019; silverbolt: Xvfb :95 + software GL like T014). Check the first frame isn't black.
4. Score with the T016 scorer (`score_positions_v2_contacts.py`, 0.55 m), giving the per-contact CSV too.
5. "Moments": compare with plain DynamicGap on the same stage (silverbolt T016 B150 contacts CSV and jazz T019
   metrics, both in the ops repo). List time windows where this model is clearly doing better: passes through a cluster
   without contact where DynamicGap was in contact or stalled (robot speed < 0.1 m/s for > 5 s) at a similar point
   of the route. For each: stage, t into episode, robot position, what happened (1 line), video timestamp.
6. Deliverables: labelled mp4 in the share and on OneDrive `gtonedrive:il_where_il_shines_2026-12-19/` (video only),
   2-3 short clips (≤ 20 s, 720 px, < 6 MB each) of the best moments + their DynamicGap counterparts if in a video,
   into `~/ops_dynamicgap/ops/silverbolt/il_shines_hg_iwr_r14/`, plus the metrics + contacts CSVs there.
7. Leave nothing running. Report: table (outcome, time, contacts, contact s, closest, stalled s) next to DynamicGap's, and the moments list.
