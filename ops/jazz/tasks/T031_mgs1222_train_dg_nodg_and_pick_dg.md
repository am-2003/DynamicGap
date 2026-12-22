# T031: train the MGS 1222 BC models (with / without DynamicGap cost), pick the dg checkpoint in closed loop

Context (Aditya): new MGS demos were recorded today on suite `mgs_train_1222.yaml` (the 7 non-eval stages of
`best_case_MGS_scenarios_1221_v5`) into `/root/il_data/mgs_train_1222`, non-compliant peds (T029), ped speed 0.25,
projection_operator false. DynamicGap in the container is on branch `mgs_bc` (c2e7ace, built 2026-12-22 12:57), which
contains upstream ivaROS `imitation_learning` (Sabiq's RViz visible-peds change) plus `il_train --save_every` and
`il_pick_ckpt`. Silverbolt is being brought to the same settings in parallel (its T020) and will pick the nodg checkpoint.
Aditya authorised this whole task; data collection is finished.

1. **What is running.** The last heartbeat showed a roslaunch (`benchmark_resume:=true record_data:=true`).
   Find out what it is (args, start time, log). If it is Aditya's manual-gap launch of `mgs_train_1222.yaml`
   (or any launch started today with `man_gap:=true`), stop it with:
   `docker exec il_aditya pkill -INT -f benchmark_resume:=true; docker exec il_aditya pkill -f roslaunch`
   and confirm nothing is left. If it is anything else (an eval campaign, il_eval_*), do not stop it: report needs-human.
2. **Settings check** (report each value): `docker exec il_aditya bash /root/share/parity_check.sh > ops/jazz/parity_mgs1222.txt`
   (if that script path is missing, use `ops/parity_check.sh` from this clone via `docker exec -i il_aditya bash -s < ops/parity_check.sh`).
   Confirm: dynamic_gap branch mgs_bc commit c2e7ace with no uncommitted changes, and
   `/root/arena_ws/devel/.private/dynamic_gap/lib/libdynamic_gap.so` newer than every file in its src/ and include/;
   `VMAX = lp("VMAX", 0.25)`; `projection_operator: false` in simulation-setup `configs/mbf/local/dgap_local_planner_params.yaml`;
   pedsim `ped_agent.cpp` md5 `248032250af5ebd4c1bebdd48984a58a` (T029 patched). Any mismatch: stop and report.
3. **Data.** List `/root/il_data/mgs_train_1222` (sessions, episodes, outcomes; `rosrun dynamic_gap il_check_session <dir>` on each if it helps).
   Then: `rosrun dynamic_gap il_build_dataset --out /root/il_data/datasets/mgs_train_1222 /root/il_data/mgs_train_1222/*`
   Report the train/val/test example counts and how many episodes were dropped and why.
4. **Train** (in the container, background, one after the other; each should take well under 2 h; check the first minutes):
   ```
   D=/root/il_data/datasets/mgs_train_1222; M=/root/il_data/models
   rosrun dynamic_gap il_train --data $D --out $M/mgs1222_dg_seed0 --residual --save_every 20 > $M/mgs1222_dg_seed0.log 2>&1
   rosrun dynamic_gap il_train --data $D --out $M/mgs1222_nodg_seed0 --save_every 20 > $M/mgs1222_nodg_seed0.log 2>&1
   ```
   Wait for both (poll every few minutes, up to 4 h total). Report best epoch, val metrics, DynamicGap cost weights (dg),
   number of checkpoints in each `ckpts/`. `--save_every` is new code, not yet run anywhere: if it crashes, report the traceback
   and stop (don't patch code).
5. **Hand-off for silverbolt** (in this clone, so poll.sh pushes it):
   - `ops/jazz/mgs1222/models/mgs1222_nodg_seed0/`: copy the whole nodg run folder (model.pt, gap_scorer.json, result.json,
     history.csv, ckpts/). If it is over 60 MB, copy only gap_scorer.json files (top level + every ckpts/epNNNN/) plus result.json and history.csv.
   - Selection suite: `rosrun dynamic_gap il_crowd_scenarios --name il_select_v1 --peds 35 --layouts mixed_edge,route_scatter --variants 2 --path-len 17 --band 5 --goal-free 3 --corridor 6 --goal-share 0.1 --episodes 2 --seed 7 --preview /root/il_data/il_select_v1_preview`
     (refuses to overwrite; if il_select_v1 already exists, use the existing files and say so). Copy the suite yaml, every scenario
     json it lists and the preview PNGs to `ops/jazz/mgs1222/il_select_v1/`, plus `md5.txt` (md5sum of each file).
6. **Pick the dg checkpoint** (closed loop, on il_select_v1, NOT on the eval stages). Check nothing runs (rule 2), then:
   ```
   docker exec -d il_aditya bash -ic 'unset IL_DRIVE_REMOTE; mkdir -p /root/il_data/evals; rosrun dynamic_gap il_pick_ckpt --run /root/il_data/models/mgs1222_dg_seed0 --suite il_select_v1.yaml --out /root/il_data/evals/mgs1222_dg_pick > /root/il_data/evals/mgs1222_dg_pick.log 2>&1'
   ```
   Watch the first ~10 min: the first checkpoint's launch comes up, episodes run, no errors. Report the number of models
   (checkpoints + valbest) x 8 episodes and an ETA. Leave it running; don't wait for it to finish.

Report: everything above, plus the exact paths. Delete nothing (move to `/root/il_data/to_be_deleted` if needed).
