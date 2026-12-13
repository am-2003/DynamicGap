# T001: start the HG-IWR generalization campaign at pedsim_vmax 0.25 (shard 1/2 on jazz)

Same experiment as the finished 0.5 run (base BC vs HG-DAgger + IWR r14; v3, v7, v10, sg5, sg7;
150 episodes per model per stage, topped up to >= 130 valid), now with pedestrian speed 0.25.
This PC runs shard 1/2 (stages v3, v10, sg7). The other PC runs the other shard.

Steps:
1. Check nothing is running (rule 2). If a campaign, eval or roslaunch is running, stop here and report.
2. Record, without changing anything:
   - line ~214 of `/root/arena_ws/src/arena/arena-rosnav/task_generator/task_generator/constants.py`
     (must read `VMAX = lp("VMAX", 0.25)`; if not, stop and report failed);
   - `git -C /root/arena_ws/src/arena/simulation-setup rev-parse HEAD` (training on sunstreaker used
     fc62229aea30a7b5c5bb4b0977920b0f7331357c) and the `projection_operator` line of
     `configs/mbf/local/dgap_local_planner_params.yaml` there (training had it false). Do not change it.
3. Create the plan (inside the container) exactly like this:
   ```
   P=/root/arena_ws/src/planners/dynamic_gap/il_tools/eval_plans
   sed -e "s/^name: hg_iwr_generalization/name: hg_iwr_generalization_pedsim_vmax0.25/" \
       -e "s|^out_root: /root/share/evals|out_root: /root/share/evals/pedsim_vmax0.25|" \
       -e "s/il_eval_sg10_35ped_shelves/il_eval_sg7_35ped_shelves/" \
       $P/hg_iwr_generalization.yaml > $P/hg_iwr_generalization_vmax025.yaml
   mkdir -p /root/share/evals/pedsim_vmax0.25
   ```
   Check the new file: name, out_root, stages v3 v7 v10 sg5 sg7 (no sg10), both model paths exist.
4. X access: `DISPLAY=:1 xhost +local:root` on the host (check `ls /tmp/.X11-unix` for the display).
   If it fails, stop: needs-human.
5. Start: `~/aditya_il_share/scripts/run_campaign.sh il_aditya /root/arena_ws/src/planners/dynamic_gap/il_tools/eval_plans/hg_iwr_generalization_vmax025.yaml 1/2`
6. Wait about 10 minutes, then check `~/aditya_il_share/scripts/run_campaign.sh il_aditya status` and the newest
   `/root/share/evals/hg_iwr_generalization_vmax025_*.out`: the first chunk must be producing episodes
   (no "0 episodes", no rosmaster dying in the first seconds). If chunk 1 died, report failed with the error lines.
7. Report: the values from step 2, the plan check, the start time, and the first status lines.
