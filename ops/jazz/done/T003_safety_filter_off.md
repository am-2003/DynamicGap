# T003: turn the safety filter off on jazz to match training (projection_operator: false)
Status: done
When: 2026-12-13 16:43 EST on jazz

## Done
- Checked nothing was running in `il_aditya`: campaign status says "nothing running"; no `roslaunch`/`il_eval` processes.
- In `/root/arena_ws/src/arena/simulation-setup` (branch `imitation_learning`, `fc62229`): copied
  `configs/mbf/local/dgap_local_planner_params.yaml` to `.yaml.orig` (it did not exist before).
- Changed the one line `  projection_operator: true` to `  projection_operator: false`.
- Started nothing; no rebuild.

## Results
`git diff` in simulation-setup (one line changed, no other tracked changes):

```diff
diff --git a/configs/mbf/local/dgap_local_planner_params.yaml b/configs/mbf/local/dgap_local_planner_params.yaml
index 52f1dea..a04b49c 100644
--- a/configs/mbf/local/dgap_local_planner_params.yaml
+++ b/configs/mbf/local/dgap_local_planner_params.yaml
@@ -9,7 +9,7 @@ controllers:
 DynamicGapPlannerROS:
   # PlanningMode
   holonomic: true # rto drives with the HoloSecondOrder flatland plugin
-  projection_operator: true
+  projection_operator: false
   egocircle_prop_cheat: false
   gap_feasibility_check: true
   perfect_gap_models: false
```

- Matches the reference: `diff` against `ops/reference/training_sunstreaker_2026-11-28/simulation-setup.diff`
  shows no differences. The blob hashes (`52f1dea..a04b49c`) are also the same, so the whole file is
  identical to the one used in training.

## Problems / needs
- No errors, nothing needed from a person.
- The file had no local changes before this task, so it was at `projection_operator: true` (filter on).
  Evals already run on jazz with this config, e.g. `campaign_hg_iwr_generalization_pedsim_vmax0.5`, were
  presumably run with the filter on; don't mix them with new filter-off runs.
- The setting is read at launch, so it applies from the next launch. It has not been tested in a sim run.
