# T030 (silverbolt): how often did the shadow model agree with DynamicGap? (no-dyn runs T025 + T027)

Analysis only, no sim starts/stops, no deletions. Run after T029.
Watching the 5 contact clips, DynamicGap's pick (`*`) often had a low model softmax (1-20%) in the seconds before
contact while the model put 75-95% on another gap. Check whether that is real or cherry-picked.

1. Find where the shadow `manual_gap_sample` messages (with `model_score`, `dg_pick_idx`, `selected_idx`) went for
   run `silverbolt_ff0_nodyn` (session bags under the T025/T027 roots; il_bags helpers). If they were not recorded in
   any bag, say so plainly and stop (do not rerun anything).
2. Per decision: n candidates, softmax over model_score, p(DG pick), whether DG pick == model argmax, and whether
   DG cost was infinite for the model's argmax. Time-align to the episode via the episodes csvs
   (`ops/silverbolt/ewan_nodyn/episodes_*.csv`) and the contacts csvs.
3. Table `ops/silverbolt/t030/agreement.csv` per (stage, episode): decisions, agree_rate, median p(DG pick), and the
   same restricted to (a) the 3 s before each contact, (b) decisions with >= 3 candidates, (c) all non-contact episodes.
   Plus pooled: contact-episode pre-contact windows vs all other 3 s windows that had >= 1 ped within 1.5 m
   (Mann-Whitney on p(DG pick) and Fisher on agree). Script -> `ops/silverbolt/t030/agreement_t030.py`.
4. Commit (am-2003, no Claude attribution), report `ops/silverbolt/done/T030_shadow_agreement.md` with the pooled table.
