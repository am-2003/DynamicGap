# T023: round 2 of the nodg_s5 checkpoint pick (top 4 of round 1 x 40 episodes)

Context (Aditya): round 1 ran all 21 candidates of `mgs1222_nodg_s5_seed0` x 8 episodes on il_select_v1
(`/root/il_data/evals/mgs1222_nodg_s5_pick`). Round 2 re-runs the top 4 with 10 episodes per stage (40 each) to pick
reliably. Aditya authorised this task. Plan: project doc mgs1222-training-eval-plan.md.

1. **Round 1 must be finished**: the log `/root/il_data/evals/mgs1222_nodg_s5_pick.log` ends with `picked ...` and no
   il_pick_ckpt/il_eval_model/roslaunch is running. If it is still running, poll every 5 min up to 60 min, else report and stop.
2. **il_tools up to date** (Python only, no build): in `/root/arena_ws/src/planners/dynamic_gap`,
   `git fetch https://github.com/am-2003/DynamicGap mgs_bc && git merge --ff-only FETCH_HEAD`; head must be 4734b48 or later.
3. **Re-rank round 1** with the fixed code (drops models with < 6 valid episodes, contact time breaks ties) and report the full table:
   `rosrun dynamic_gap il_pick_ckpt --run /root/il_data/models/mgs1222_nodg_s5_seed0 --suite il_select_v1.yaml --out /root/il_data/evals/mgs1222_nodg_s5_pick --report-only`
   Also report per model: valid episodes, collision episodes, contact time, goals, mean time to goal, min ped distance
   (from `/root/il_data/evals/mgs1222_nodg_s5_pick/summary.csv`). Copy that summary.csv to `ops/silverbolt/mgs1222_nodg_s5_round1_summary.csv`.
4. **Round-2 suite**: copy `il_select_v1.yaml` (suites folder) to `il_select_v1_x10.yaml` with every stage's `episodes: 2` changed to
   `episodes: 10` and nothing else changed (refuse if il_select_v1_x10.yaml exists and differs). Report the diff.
5. **Round 2**: TOP4 = the first 4 model names of the re-ranked table (comma-separated, e.g. ep0035,ep0050,ep0005,valbest). Check nothing runs, then:
   ```
   docker exec -d il_aditya bash -ic 'unset IL_DRIVE_REMOTE; rosrun dynamic_gap il_pick_ckpt --run /root/il_data/models/mgs1222_nodg_s5_seed0 --suite il_select_v1_x10.yaml --out /root/il_data/evals/mgs1222_nodg_s5_pick_r2 --only TOP4 --min-valid 30 > /root/il_data/evals/mgs1222_nodg_s5_pick_r2.log 2>&1'
   ```
   4 models x 40 episodes, ~3.5 h. Watch the first ~10 min, report the start time and ETA, leave it running.
   (Its result overwrites `<run>/picked/`; round 1's pick.json is kept in the round-1 output folder's log.)

Delete nothing.
