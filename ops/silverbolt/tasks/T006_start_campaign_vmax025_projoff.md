# T006: start the HG-IWR generalization campaign at pedsim_vmax 0.25, safety filter off (full plan, this PC only)

Approved by Aditya. Same experiment as the finished 0.5 run, same two models, all five stages on this PC
(no sharding). Only the setup changes: Pedsim.VMAX 0.25 and projection_operator false (both match the
HG-IWR training rounds).

1. Check nothing is running (rule 2). If anything is, stop and report.
2. Verify, and stop with status failed if any differs:
   - constants.py: `VMAX = lp("VMAX", 0.25)`
   - simulation-setup `configs/mbf/local/dgap_local_planner_params.yaml`: `projection_operator: false`
   - models used by `/root/arena_ws/src/planners/dynamic_gap/il_tools/eval_plans/hg_iwr_generalization.yaml`
     are exactly `base_bc: /root/il_data/models/aditya_ewan_r0_retrain_seed2` and
     `hg_iwr_r14: /root/il_data/models/aditya_ewan_hg_iwr_r14_seed0` (the 0.5 run's models), and their
     content checksums equal the parity check's: run the same command as parity_check.sh
     (`cd DIR && find . -type f ! -name '*.log' | sort | xargs md5sum | md5sum | cut -c1-10`):
     base_bc 36c34f14b1, hg_iwr_r14 5f37989ee5.
3. Create the plan (inside the container):
   ```
   P=/root/arena_ws/src/planners/dynamic_gap/il_tools/eval_plans
   sed -e "s/^name: hg_iwr_generalization$/name: hg_iwr_generalization_pedsim_vmax0.25_projop_off/" \
       -e "s|^out_root: /root/share/evals.*|out_root: /root/share/evals/pedsim_vmax0.25_projop_off   # results land on the host disk|" \
       -e "s/il_eval_sg10_35ped_shelves/il_eval_sg7_35ped_shelves/" \
       $P/hg_iwr_generalization.yaml > $P/hg_iwr_generalization_vmax025_projoff.yaml
   ```
   Check the new file with `diff $P/hg_iwr_generalization.yaml $P/hg_iwr_generalization_vmax025_projoff.yaml`:
   the only differences must be name, out_root and sg10 -> sg7. Stages: v3, v7, v10, sg5 (chunk 15), sg7 (chunk 15);
   episodes 150, chunk 30, min_valid 130, max_extra_chunks 10, port 11312, from_suite il_eval_heldout_v2.yaml.
4. `mkdir -p /root/share/evals/pedsim_vmax0.25_projop_off` and write `SETUP.txt` there with: date, the
   VMAX line, the projection_operator line, `git rev-parse HEAD` of arena-rosnav, simulation-setup and
   dynamic_gap, `git diff --stat` of each, the plan file content, and the two model checksums.
5. X access: `DISPLAY=:1 xhost +local:root` (find the display in /tmp/.X11-unix). If it fails: needs-human.
6. Start: `~/run_campaign.sh il_aditya /root/arena_ws/src/planners/dynamic_gap/il_tools/eval_plans/hg_iwr_generalization_vmax025_projoff.yaml 1/1`
7. Wait ~12 minutes; check `~/run_campaign.sh il_aditya status` and the newest `.out` in /root/share/evals:
   chunk 1 must be producing episodes (look at the chunk's metrics.csv row count or the repeat.log).
   If it died, report failed with the error lines (do not restart it).
8. Report: the step-2 checks, the plan diff, the SETUP.txt path, start time, first status lines.
