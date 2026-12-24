# T025: DynamicGap, no dynamic agents in the global planner, Ewan v7..v11, RViz-recorded with purple global plan + softmax labels (LOCAL changes)

Abdel asked: remove dynamic agents from the global planner and rerun Ewan's 10 envs (50ped_daniel v2..v11) with
DynamicGap. Aditya wants the RViz recording to show the global plan (purple) and the softmax overlay from Anthony's
`score_labels` (in `ops/jazz/t041/score_labels/`). **Split: silverbolt runs v7..v11 (this task), jazz v2..v6 (jazz T041).**. **These changes stay LOCAL on this PC: no PR, no push of
them to any DynamicGap/arena branch** (Abdel wants them separate so they can't break existing code). Aditya authorised
the edits, rebuild and run. Back up everything you change so it can be reverted; delete nothing.

1. **Pre-checks.** Nothing running (rule 2). dynamic_gap on `mgs_bc` (fast-forward to 4734b48 if behind) and clean;
   pedsim T029-style patch in place (force factor 0 really 0); VMAX 0.25; projection_operator false. Kill stale
   `rviz_recording` processes on :95 first (jazz T040 attempt 1 problem). Base BC model
   `/root/il_data/models/aditya_ewan_r0_retrain_seed2/gap_scorer.json` must exist (report md5); if missing, needs-human. RViz on silverbolt has no GPU GL: record_view.sh sets IL_SOFTWARE_GL=1; the recording check must show a non-black RViz. Check the 5 scenario jsons exist in gru_learn/scenarios with the same md5 as jazz (see jazz T035/T036 reports); if not, report.
2. **Global planner without dynamic agents** (ivaROS/arena-simulation-setup commit ac375646): in
   `/root/arena_ws/src/arena/simulation-setup/entities/robots/rto/configs/costmaps/global_costmap_params.yaml`
   make sure these two lines are present (the commit adds them to an empty file):
   ```
   global_frame: map
   static_map: true
   ```
   Back up first (`.bak_nodyn`), report before/after and the repo's git status/commit. After launch confirm the values
   under `/rto/move_base_flex/global_costmap/` and that pedestrians no longer appear in the global costmap.
3. **Local code**, in a NEW LOCAL branch of the container's dynamic_gap: `git checkout -b shadow_labels_local`, then
   - `git am ops/jazz/t041/shadow_labels_local.patch` (or `git apply`): adds `/learned_gap_scorer_shadow` (DynamicGap
     drives; the learned scorer only scores each tick's candidates; `manual_gap_sample` is published with `model_score`
     and `selected_idx` = DynamicGap's pick) and makes the global plan snippet purple (r 0.5, b 0.5).
   - Anthony's score labels: `git apply ops/jazz/t041/score_labels/dynamic_gap.patch` (il_score_labels, test, docs,
     arena.rviz MarkerArray on `/rto/model_score_labels`); if it doesn't apply, copy from `files/` per its README.
     `chmod +x il_tools/il_score_labels`. Don't apply arena-rosnav.patch (it only starts the node in learned mode).
   - In `rviz/arena.rviz` enable the global plan display: MarkerArray on `/rto/relevant_global_plan_snippet` under
     Dynamic Gap/Trajectories (add it if missing), `Enabled: true`.
   - Commit locally ("LOCAL ONLY ..."), never push. `catkin build dynamic_gap`. Run
     `python3 il_tools/test/test_il_score_labels.py` (sourced) and report.
4. **Run** (pedsim ff 0, vmax 0.25): suite `ewan_daniel_v7v11_nodyn_rec.yaml` (new, refuse to overwrite; the v7..v11 stages of `ops/jazz/t035/ewan_replicate_1222.yaml`
   = `0_50ped_middle_start_vN.json`, 5 episodes each, timeout 180 s). Start
   `record_view.sh /root/il_data/ewan_nodyn_rec/video second`, then
   `roslaunch arena_bringup start_trials.launch tm_modules:=benchmark benchmark_suite:=`ewan_daniel_v7v11_nodyn_rec.yaml` ped_vmax:=0.25 record_il:=true il_data_root:=/root/il_data/ewan_nodyn_rec il_operator:=dynamicgap_auto`
   with `/learned_gap_scorer_shadow true` and `/learned_gap_scorer_path <base BC gap_scorer.json>` on the parameter server
   before the planner starts (benchmark relaunch included; find the cleanest local way, e.g. a small wrapper or args,
   and check the planner log "learned gap scorer SHADOW ... loaded"). Do NOT set learned_gap_scorer or man_gap.
   Start `rosrun dynamic_gap il_score_labels __ns:=/rto` once `benchmark_resume` is true; restart it if it dies.
   **Checks within 3 min, else stop and report:** robot driving (DynamicGap, cmd_vel non-zero), `/rto/manual_gap_sample`
   at planner rate with finite `model_score`s, `/rto/model_score_labels` publishing, and a still from the recording
   (`ops/silverbolt/t025/recording_check.jpg`) showing RViz with robot, peds, DynamicGap trajectories, the purple global plan and `NN% (score)` labels,
   not black. Keep a move_base_flex watchdog as in jazz T040 (if it dies: stop, move aside, rerun).
5. **After the run**: score with `ops/jazz/ewan_analysis/score_t038.py` (run name `silverbolt_ff0_nodyn`); compare per env with jazz T035's `jazz_ff0` (v7..v11: 0/25) and jazz T040 (v11 4/10); silverbolt never ran these before.
   Cut a 12 s clip centred on each contact (first contact -6 s .. +6 s, cap 15 s) with `ops/jazz/ewan_v6v11_rec/make_clips_t040.py`'s
   overlay plus "global planner: static map only"; also a full labelled video. Clips to `ops/silverbolt/ewan_nodyn/clips/` (< 3 MB each); upload
   all to `gtonedrive:ewan_replicate_1222/nodyn_global_planner/silverbolt/`.
6. **Leave the changes in place** but write `ops/silverbolt/t025/REVERT.md`: exact commands to restore the costmap file, switch dynamic_gap
   back to mgs_bc and rebuild.
**RECORDING IS MANDATORY (Aditya).** Never run, or count, an episode that is not screen-recorded. If the recording check
fails, stop the sim, fix the recording (stale RViz on :95, Xvfb, `IL_SOFTWARE_GL=1` / LIBGL_ALWAYS_SOFTWARE for RViz,
display size, ffmpeg) and restart from the first stage; repeat until the still shows RViz with the labels. Re-check the
recording file is still growing every ~10 min during the run; if it stops, stop the sim and restart the affected stage.
If you can't get a recording working, stop and report needs-human rather than running unrecorded.
Report: changes, checks, per-env table vs before, clip list.
