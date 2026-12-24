# T030: how often did the shadow model agree with DynamicGap? (no-dyn runs T025 + T027)
Status: done
When: 2026-12-24 12:30 EST on silverbolt

## Done
- **Pre-check:** nothing was running in il_aditya (no roslaunch, il_eval, rosmaster or gzserver), before and after. This was analysis only: no sim was started or stopped, and nothing was deleted.
- **Step 1, where the shadow samples are:** they were recorded. `/rto/manual_gap_sample` (ManualGapSample schema 5, with `model_score`, `dg_pick_idx` and `selected_idx`) is in both session bags:
  - T025 (v7-v11): `/root/il_data/ewan_nodyn_rec/il_gap_selection/dgap_26-12-24_09-24-05_ewan_50ped_daniel_v7/session_0.bag`, 7203 msgs.
  - T027 (v2-v6): `/root/il_data/ewan_nodyn_rec_v2v6/il_gap_selection/dgap_26-12-24_10-15-42_ewan_50ped_daniel_v2/session_0.bag`, 8526 msgs.
  - The small `2026-12-24_*` bags beside them have no samples.
  - I read them with `il_bags.load_samples`.
- **Step 2, per-decision table:** `t030/decisions.csv`, 15,326 rows.
  - **What a decision is:** a sample inside an episode window (episodes csv `reset_sim_time..end_sim_time`, matched on sim-time `header.stamp`) where:
    - `in_reset_window` is false,
    - `dg_pick_idx >= 0`,
    - at least one `model_score` is finite.
  - **Softmax:** taken over the finite scores, exactly as `il_score_labels` computes it. The finite scores are the feasible+shown candidates, so p(DG pick) is the same number as the `*` percentage in the clips.
  - **Columns:** n candidates and n scored; p(DG pick) and p(argmax); agree (DG pick == model argmax); `dg_cost` of both and whether the argmax's DG cost is infinite; min ped distance; and pre-contact / window tags.
  - **Samples skipped:** 294 in the reset window, 107 where DG followed no gap trajectory, 2 outside an episode. None had a DG pick without a score.
  - **Ped distance:** centre to centre, taken from T029's `tracks_nodyn.pkl` at 10 Hz. I dropped frames before 0.7 s because of the T029 pre-reset artifact.
- **Step 3, script and outputs:** the script is `t030/agreement_t030.py`, run inside il_aditya. Outputs in `ops/silverbolt/t030/`:
  - `agreement.csv`: one row per (stage, episode) for all 50 episodes, with:
    - decisions, agree_rate and median p(DG pick);
    - the same three for (a) `pre3s_` (3 s before each contact), (b) `ge3_` (≥ 3 scored candidates) and (c) `noncontact_ep_`;
    - mean n scored, and the share of disagreements where the model's argmax had infinite DG cost.
    - Pooled rows at the end: ALL, contact_eps, noncontact_eps.
  - `per_contact.csv`: one row per contact.
  - `pooled.csv`: the tests.
  - `log_run.txt` and `skipped.txt`.
  - **How the pooled comparison is built:**
    - Group A is the 5 pre-contact windows, `[contact t − 3 s, contact t)`.
    - Group B is every other 3 s tile, counted from reset, that does not overlap `[contact t − 3 s, contact end]` and has a ped centre within 1.5 m at some point: 408 windows.
    - Tests: Mann-Whitney (two-sided) on p(DG pick) and Fisher on agree. Each test is run at decision level, and also at window level (one median per window). The window-level version is there because the ~30 ticks within one window are strongly correlated, so the decision-level p-values are too optimistic.
- **Step 4, commit:** I did not commit. Hard rule 4 says poll.sh commits and pushes; it overrides the task's "commit" step. `ops/silverbolt/t030/` and this report are left for poll.sh. `decisions.csv` is 1.9 MB.

## Results
**Pooled: contact-episode pre-contact windows vs other close-ped 3 s windows (all decisions)**

| group | windows | decisions | agree rate | median p(DG) | mean p(DG) | p(DG) ≤ 20% | "clip pattern"* |
|---|---|---|---|---|---|---|---|
| 3 s before contact | 5 | 149 | 0.523 | 0.438 | 0.445 | 36.9% | 16.8% |
| other 3 s, ped ≤ 1.5 m | 408 | 11610 | 0.479 | 0.328 | 0.412 | 42.5% | 17.3% |
| decision-level test | | | Fisher p = 0.28 (OR 1.20) | MW p = 0.28 | | | |
| window-level test | | | MW p = 0.78 | MW p = 0.93 | | | |

\*"Clip pattern" means a decision where DG's pick had ≤ 20% and the model put ≥ 75% on another gap.

- Restricting to decisions with ≥ 2 or ≥ 3 scored candidates changes nothing. For ≥ 3: agree 0.466 vs 0.463, median p 0.337 vs 0.298, Fisher p = 1.0, MW p = 0.62. All rows are in `pooled.csv`.
- **Per contact** (the 30 ticks in the 3 s before each contact):

| contact | agree | median p(DG) | median p(argmax) | p(DG) ≤ 20% | clip pattern | last 1 s agree / median p(DG) |
|---|---|---|---|---|---|---|
| v3 ep3 t29.3 | 0.57 | 0.83 | 0.85 | 27% | 17% | 0.80 / 1.00 |
| v4 ep3 t31.0 | 0.23 | **0.02** | 0.70 | 73% | 27% | 0.30 / 0.09 |
| v6 ep0 t19.9 | 0.41 | **0.20** | 0.67 | 45% | 21% | 0.33 / 0.12 |
| v11 ep0 t23.6 | 0.97 | 0.74 | 0.75 | 3% | 3% | 1.00 / 0.80 |
| v11 ep2 t5.8 | 0.43 | 0.34 | 0.60 | 37% | 17% | 0.20 / 0.33 |

- **Overall:** across all 15,326 decisions, the model agrees with DG on 47.4% of ticks, with median p(DG pick) 0.317. It scores 6.5 candidates on average (1.4% of decisions have a single scored candidate).
  - Contact episodes and non-contact episodes look the same: agree 0.492 vs 0.472, median p 0.339 vs 0.312.
  - Per episode, agreement ranges from 0.28 to 0.69. v8, v9 and v11 are the lowest stages; v3 and v5 are the highest.
- **When they disagree:** in 14.5% of disagreements, the model's argmax is a trajectory whose DynamicGap cost is infinite (a pose too close to an obstacle).
  - In the pre-contact windows this share is 0-54% per contact (v3 ep3 54%, v11 ep2 41%, v6 ep0 35%, v4 ep3 17%, v11 ep0 0%).
  - The model therefore often prefers a trajectory DG rejects as colliding.
- **Answer: the low-softmax pattern is real, but it is not specific to contacts.**
  - It is clearly present before 2 of the 5 contacts (v4 ep3, v6 ep0) and partly before v11 ep2. Before v3 ep3 and v11 ep0 the model mostly agreed with DG (median p 0.83 and 0.74).
  - It is just as common in every other close-ped window: DG's pick is at ≤ 20% in 42.5% of those decisions, and "confident disagreement" is 17.3% there against 16.8% before contacts.
  - No test comes close to significance. With only 5 contact windows the power is low, but the point estimates also go the "wrong" way: slightly more agreement before contacts.
  - So the clips do not show the model seeing contacts coming that DG missed. The model disagrees with DG about half the time everywhere.

## Problems / needs
- Commit is left to poll.sh (rule 4). The task's step 4 asked me to commit; I followed the hard rule.
- **Caveats:**
  - The softmax is only relative within one tick, and ~6.5 candidates means a uniform guess would get ~15%.
  - Model scores come from base BC `aditya_ewan_r0_retrain_seed2` (T025), scoring DG's own candidate set.
  - Results are for the 5 contacts of this one run only.
- Run files are also in `~/il_share/t030_run/`. A first output, without the "clip pattern" column, was moved to `~/il_share/t030_run/_discarded/out_v1_no_confident_col/`.
- Nothing needs a human.
