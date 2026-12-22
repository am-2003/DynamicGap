# T021: pick the nodg checkpoint in closed loop on il_select_v1 (same as jazz's dg pick)

Context (Aditya): jazz trained `mgs1222_dg_seed0` and `mgs1222_nodg_seed0` (jazz T031) and is picking the dg checkpoint.
Silverbolt picks the nodg one. Your T020 settings match jazz (parity diff: only jazz's RViz MGS-tool edits, not used by
learned-scorer evals). Aditya authorised this task.

1. `git pull` this clone. Inputs: `ops/jazz/mgs1222/il_select_v1/` (suite, 4 scenario jsons, md5.txt) and
   `ops/jazz/mgs1222/models/mgs1222_nodg_seed0/` (model.pt md5 `ac2570ea24e039eee8a7c542f8dbd79d`).
2. Check nothing is running (rule 2).
3. Install (refuse to overwrite: if any target exists and differs, stop and report):
   - `il_select_v1.yaml` -> `/root/arena_ws/src/arena/arena-rosnav/arena_bringup/configs/benchmark/suites/`
   - `il_select_v1_*.json` -> `/root/arena_ws/src/arena/simulation-setup/worlds/gru_learn/scenarios/`
   - the model folder -> `/root/il_data/models/mgs1222_nodg_seed0/` (docker cp)
   Verify md5s in the container against `md5.txt` and the model.pt md5 above.
4. Start the pick:
   ```
   docker exec -d il_aditya bash -ic 'unset IL_DRIVE_REMOTE; mkdir -p /root/il_data/evals; rosrun dynamic_gap il_pick_ckpt --run /root/il_data/models/mgs1222_nodg_seed0 --suite il_select_v1.yaml --out /root/il_data/evals/mgs1222_nodg_pick > /root/il_data/evals/mgs1222_nodg_pick.log 2>&1'
   ```
   Expect 3 models (ep0020, ep0040, valbest) x 8 episodes. Watch the first ~12 min: the learned scorer loads
   (`learned_gap_scorer: True` in launch.log), episodes run, no errors. On jazz move_base_flex sometimes segfaults
   (`libmbf_abstract_server.so`); il_eval_model handles it. If it happens here, note which model/episode (kernel log via `dmesg` if readable).
   RViz on silverbolt has no GL; il_eval_model uses its own Xvfb, so black videos are expected and fine.
5. Report the start time, ETA, and anything odd. Leave it running.

Delete nothing.
