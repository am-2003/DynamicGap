# Model score labels in RViz

Shows the learned gap scorer's score next to every candidate trajectory, all at once.
No C++ changes, nothing to rebuild.

## Reading a label: `* 41% (0.6) !`

- `*`: the trajectory the robot follows
- `41%`: softmax over the candidates at that moment (relative preference, not a chance of being safe)
- `(0.6)`: the model's raw score, only comparable within the same moment
- `!`: DynamicGap's cost for this trajectory is infinite

## Install

Made against branch `imitation_learning`: dynamic_gap `de41142`, arena-rosnav `ba06050a8`.
From the workspace's `src` folder, with this folder unzipped at `/path/to/score_labels`:

    git -C planners/dynamic_gap apply /path/to/score_labels/dynamic_gap.patch
    git -C arena/arena-rosnav apply /path/to/score_labels/arena-rosnav.patch

If a patch does not apply (different branch), `files/` has the full changed files. Copy
`il_tools/il_score_labels` (keep it executable: `chmod +x`), then add by hand the `<node>` line in
`start_trials.launch` and the MarkerArray display on `/rto/model_score_labels` in `arena.rviz`.
Do not overwrite those two files if yours have other changes.

The planner must publish `manual_gap_sample` with `model_score` (schema 3 or later).

## Use

- Live: starts by itself with `learned_gap_scorer:=true`, so `il_eval_model` videos show the labels.
- Recorded bags: see "See the scores in RViz" in `docs/LEARNED_GAP_SCORER.md`.
- Test: `python3 il_tools/test/test_il_score_labels.py` (workspace sourced)
