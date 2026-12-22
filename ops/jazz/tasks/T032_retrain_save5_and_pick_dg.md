# T032: retrain both MGS 1222 models with a checkpoint every 5 epochs (no early stop), then pick dg again

Context (Aditya): T031's runs stopped early (patience 50) with a checkpoint every 20 epochs, leaving only 2-3 candidates.
Aditya wants a real closed-loop selection. Same dataset, same settings; only the checkpoint spacing and stopping change.
Aditya authorised this task.

1. **Wait for T031's dg pick** to finish (`/root/il_data/evals/mgs1222_dg_pick.log` ends with `picked ...`, and no
   `il_eval_model`/`roslaunch` left; ETA ~14:27 CST). Poll every 5 min, up to 90 min. If it isn't done by then, report and stop.
   Report its ranking (the table it prints) and `/root/il_data/models/mgs1222_dg_seed0/picked/pick.json` "picked".
2. **Train** (background, one after the other, ~2-4 min each):
   ```
   D=/root/il_data/datasets/mgs_train_1222; M=/root/il_data/models
   rosrun dynamic_gap il_train --data $D --out $M/mgs1222_dg_s5_seed0 --residual --save_every 5 --epochs 100 --patience 1000 > $M/mgs1222_dg_s5_seed0.log 2>&1
   rosrun dynamic_gap il_train --data $D --out $M/mgs1222_nodg_s5_seed0 --save_every 5 --epochs 100 --patience 1000 > $M/mgs1222_nodg_s5_seed0.log 2>&1
   ```
   Expect 20 checkpoints each (ep0005..ep0100). Report best (val-loss) epoch and val/test metrics, dg cost weights.
3. **Hand-off:** copy `mgs1222_nodg_s5_seed0` to `ops/jazz/mgs1222/models/` (if >60 MB, only gap_scorer.json files +
   result.json + history.csv + model.pt). Report model.pt md5.
4. **Pick dg_s5** (check nothing runs first):
   ```
   docker exec -d il_aditya bash -ic 'unset IL_DRIVE_REMOTE; rosrun dynamic_gap il_pick_ckpt --run /root/il_data/models/mgs1222_dg_s5_seed0 --suite il_select_v1.yaml --out /root/il_data/evals/mgs1222_dg_s5_pick > /root/il_data/evals/mgs1222_dg_s5_pick.log 2>&1'
   ```
   21 models x 8 episodes (~11 min each, ~4 h). Watch the first ~12 min, report start time and ETA, leave it running.

Delete nothing.
