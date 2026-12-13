# T005: turn the safety filter off to match training (projection_operator: false)
Status: done
When: 2026-12-13 16:16 EST on silverbolt
## Done
- Checked nothing was running: `run_campaign.sh il_aditya status` says "nothing running", and no
  roslaunch / il_eval / roscore process was in the container.
- simulation-setup (branch `imitation_learning`, `fc62229`) had no local changes before the edit.
- Copied `configs/mbf/local/dgap_local_planner_params.yaml` to `dgap_local_planner_params.yaml.orig`
  beside it (it did not exist before; it now shows as an untracked file in `git status`).
- Changed the one line, `projection_operator: true` -> `false`. No rebuild. Nothing was started.
## Results
`git diff` in simulation-setup: one changed line, and the full output is **identical** to
`ops/reference/training_sunstreaker_2026-11-28/simulation-setup.diff` (checked with `diff`,
including the blob hashes `52f1dea..a04b49c`, so the whole file matches the training one):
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
- The file parses as YAML and the value reads as `False`.
- The setting should take effect at the next launch (from reading the code, not tested in a run):
  `mbf_dgap.launch` loads this file, the rto override file loaded after it does not set
  `projection_operator`, and `DynamicGapConfig.cpp:77` reads the parameter.
- `Pedsim.VMAX` is 0.25, as expected.
## Problems / needs
- No errors, nothing needed from a person.
- Note: the file was unmodified (`true`) with a Nov 11 timestamp until now, so evals run on silverbolt
  before this change, including the campaign finished 2026-12-09
  (`campaign_hg_iwr_generalization_pedsim_vmax0.5`), most likely ran with the filter **on**. They should
  not be mixed with evals run from now on.
