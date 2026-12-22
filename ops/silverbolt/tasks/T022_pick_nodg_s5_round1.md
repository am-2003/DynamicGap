# T022: round 1 of the nodg_s5 checkpoint pick (21 candidates x 8 episodes on il_select_v1)

Context (Aditya): jazz retrained with a checkpoint every 5 epochs (jazz T032) and is running the dg_s5 pick. Silverbolt
picks nodg_s5. il_pick_ckpt was fixed: it now leaves out models with fewer than 6 valid episodes (move_base_flex
crashes) and breaks ties by contact time. Aditya authorised this task.

1. `git pull` this clone. Check nothing is running (rule 2). If T021's pick (`/root/il_data/evals/mgs1222_nodg_pick`) is
   still running, wait for it (poll every 5 min, up to 30 min), else report.
2. Update il_tools (Python only, no build): in `/root/arena_ws/src/planners/dynamic_gap`,
   `git fetch https://github.com/am-2003/DynamicGap mgs_bc && git merge --ff-only FETCH_HEAD` (expect 4734b48 or later). Report the head.
3. Re-rank T021 with the fixed code and report the table:
   `rosrun dynamic_gap il_pick_ckpt --run /root/il_data/models/mgs1222_nodg_seed0 --suite il_select_v1.yaml --out /root/il_data/evals/mgs1222_nodg_pick --report-only`
4. Install `ops/jazz/mgs1222/models/mgs1222_nodg_s5_seed0/` -> `/root/il_data/models/mgs1222_nodg_s5_seed0/` (refuse if it exists);
   verify model.pt md5 `8e42685b663c449f3b7064b741d62302` and 20 folders in ckpts/.
5. Start:
   ```
   docker exec -d il_aditya bash -ic 'unset IL_DRIVE_REMOTE; rosrun dynamic_gap il_pick_ckpt --run /root/il_data/models/mgs1222_nodg_s5_seed0 --suite il_select_v1.yaml --out /root/il_data/evals/mgs1222_nodg_s5_pick > /root/il_data/evals/mgs1222_nodg_s5_pick.log 2>&1'
   ```
   21 models x 8 episodes, ~4 h. Watch the first ~10 min, report start time and ETA, leave it running.

Delete nothing.
