# T003: turn the safety filter off on jazz to match training (projection_operator: false)

Decision by Aditya (same change as silverbolt T005): the evals must match the training setup, where
`simulation-setup/configs/mbf/local/dgap_local_planner_params.yaml` had `projection_operator: false`
(see ops/reference/training_sunstreaker_2026-11-28/simulation-setup.diff, the only change in that file).

1. Check nothing is running (rule 2); if a sim is running (e.g. Aditya collecting), stop and report needs-human.
2. Inside the container, in /root/arena_ws/src/arena/simulation-setup: keep a copy
   `cp configs/mbf/local/dgap_local_planner_params.yaml configs/mbf/local/dgap_local_planner_params.yaml.orig`
   (only if the .orig does not exist yet), then change exactly that one line from
   `  projection_operator: true` to `  projection_operator: false` (keep its indentation and any comment).
3. Verify: `git diff` in simulation-setup shows exactly one changed line, and it is identical to the
   reference diff's change (compare with ops/reference/training_sunstreaker_2026-11-28/simulation-setup.diff).
   This is a YAML config read at launch: no rebuild needed.
4. Report the git diff and confirm it matches the reference. Start nothing.
