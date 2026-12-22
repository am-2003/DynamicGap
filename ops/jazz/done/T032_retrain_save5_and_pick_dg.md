# T032: retrain both MGS 1222 models with a checkpoint every 5 epochs (no early stop), then pick dg again
Status: done (the dg_s5 pick is running in the background, as the task asked)
When: 2026-12-22 14:05–14:58 CST on jazz

## Done
1. **Waited for T031's dg pick**: it finished at 14:40 CST (`picked valbest -> /root/il_data/models/mgs1222_dg_seed0/picked`). Nothing was left running afterwards.
2. **Trained** both models one after the other with the exact commands from the task, from 14:41 to 14:47. Each took about 3 min and ran all 100 epochs. Each has 20 checkpoints (ep0005..ep0100).
3. **Hand-off:** `mgs1222_nodg_s5_seed0` is 40 MB, so I copied the whole folder (with ckpts/) to `ops/jazz/mgs1222/models/mgs1222_nodg_s5_seed0/`.
4. **Pick dg_s5:** I checked that nothing was running (`run_campaign.sh status` printed "nothing running", and pgrep found no roslaunch/il_eval). Then I started the pick with the exact command at **14:47:42 CST**. It queues 21 models (ep0005..ep0100 + valbest). ep0005 finished cleanly at 14:56:32 (8 episodes, 8m50s). ep0010 started next.

## Results
**T031 dg pick ranking** (`/root/il_data/evals/mgs1222_dg_pick.log`):
```
ep0020     success 7/7 (of 8), mean time to goal 56.92 s, collision episodes 7, contacts 30 (51.93 s), closest pedestrian 0.012 m
ep0040     success 8/8 (of 8), mean time to goal 48.94 s, collision episodes 6, contacts 21 (31.4 s), closest pedestrian 0.005 m
ep0060     success 7/8 (of 8), mean time to goal 59.14 s, collision episodes 8, contacts 39 (66.69 s), closest pedestrian 0.024 m
valbest    success 2/2 (of 3), mean time to goal 61.74 s, collision episodes 1, contacts 3 (4.82 s), closest pedestrian 0.263 m
rank model collision_eps/valid goal_reached
  1 valbest    1/2 2
  2 ep0040     6/8 8
  3 ep0020     7/7 7
  4 ep0060     8/8 7
```
`pick.json` "picked": **valbest** (on only 2 valid episodes; see Problems).

**Training** (dataset: train 7618 / val 1156 / test 771):

| run | best epoch (val nll) | val nll / top1 / top1@sw / switch | test nll / top1 / top1@sw / switch / blip |
|---|---|---|---|
| mgs1222_dg_s5_seed0 (residual) | 20 | 0.904 / 0.724 / 0.460 / 0.208 | 0.612 / 0.791 / 0.485 / 0.165 / 0.023 |
| mgs1222_nodg_s5_seed0 | 6 | 0.790 / 0.756 / 0.431 / 0.214 | 0.559 / 0.831 / 0.505 / 0.150 / 0.029 |

- dg cost weights at the best epoch: terminal 1.779, clearance 0.202.
- Test chance level 0.197; the operator's switch rate is 0.126 and blip rate is 0.012.
- Val nll rises after the best epoch (dg reaches about 1.36 by ep100), so the later checkpoints overfit on val nll. The closed-loop pick will show whether that matters.
- nodg's best epoch is 6, so its top-level `model.pt` is not one of the saved checkpoints.
- Logs: `/root/il_data/models/mgs1222_{dg,nodg}_s5_seed0.log`.

**Hand-off:** `ops/jazz/mgs1222/models/mgs1222_nodg_s5_seed0/model.pt` md5 `8e42685b663c449f3b7064b741d62302` (matches the container copy).

**dg_s5 pick:** started 14:47:42 CST, 21 models at about 9–11 min each. **ETA about 18:00–18:40 CST.** Log: `/root/il_data/evals/mgs1222_dg_s5_pick.log`. Output: `/root/il_data/evals/mgs1222_dg_s5_pick`. The result goes to `/root/il_data/models/mgs1222_dg_s5_seed0/picked/`.

## Problems / needs
- **T031's pick is unreliable.** move_base_flex crashed twice:
  - In **valbest** at 14:16 (`valbest: move_base_flex is gone, the remaining episodes are not valid`). Only 3 episodes were recorded and 2 were valid; the rest of the run timed out.
  - In **ep0020** at 13:49 (episode 7 invalid).

  The ranking sorts by collision episodes / valid, so valbest won with 1 collision in 2 episodes. On full runs, ep0040 was the clear best (8/8 goals, 6 collision episodes, mean 48.9 s).
- Suggestion: have il_pick_ckpt require a minimum number of valid episodes (e.g. ≥6 of 8), or re-run crashed models, before ranking. The same crash can happen in the dg_s5 pick, so check `valid_episodes` in its pick.json.
- The log has a harmless warning: `Characters replaced when decoding message pedsim_msgs/PedsimAgentsDataframe`.
- Nothing was deleted. Pedsim VMAX was not touched.
