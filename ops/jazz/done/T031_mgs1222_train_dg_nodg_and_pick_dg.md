# T031: train the MGS 1222 BC models (with / without DynamicGap cost), pick the dg checkpoint in closed loop
Status: done (the dg pick is still running in the background; steps 1-5 are finished)
When: 2026-12-22 14:33-14:56 EST on jazz (the container clock is CST, one hour behind; container times below are CST)

## Done
1. **What was running:** nothing, so nothing was stopped. The roslaunch from the last heartbeat was Aditya's manual-gap
   recording (`man_gap:=True`, `benchmark_suite:=mgs_train_1222.yaml`, `record_data:=true`, `benchmark_resume`). It
   started 13:01 CST and shut down by itself at 13:20:54 CST (log `/root/.ros/log/10e072de-fe3a-11f1-b23e-1e5dd4d65022/`).
   `pgrep roslaunch|il_eval` returned nothing and `run_campaign.sh status` said "nothing running".
   - One leftover process: an orphaned `move_base_legacy_relay.py` (pid 434806, PPID 1), running since **Mon Dec 14 03:12**
     from an old launch. I left it alone because the task doesn't cover it. Probably harmless, but worth a
     `docker exec il_aditya kill 434806` the next time nothing is running.
2. **Settings check:** `ops/jazz/parity_mgs1222.txt` (`/root/share/parity_check.sh`). Everything matches:
   - dynamic_gap: branch `mgs_bc` at commit `c2e7ace` ("il_train --save_every; il_pick_ckpt ..."), `git status` clean.
   - `libdynamic_gap.so` built 2026-12-22 12:57:28 CST. No file in `src/` or `include/` is newer (`find -newer` is empty).
   - `constants.py:214  VMAX = lp("VMAX", 0.25)` (the only VMAX line).
   - `dgap_local_planner_params.yaml`: `projection_operator: false`.
   - `ped_agent.cpp` md5 `248032250af5ebd4c1bebdd48984a58a` (has the T029 patch).
3. **Data** in `/root/il_data/mgs_train_1222/il_gap_selection/`:
   - `dgap_26-12-22_13-01-15_il_crowd_v5a_035p_mixed_edge_2`: 7 stages x 5 = **35 episodes, all GOAL_REACHED**, 1 collision
     episode, 10756 ticks (10051 usable), 617 decisions, 0 takeovers. Bag is 410 MB. `il_check_session` passes every check.
   - `2026-12-22_13-01-13`: an empty 3-second stub session (0 samples, no episodes). `il_check_session` fails it on
     samples/episodes. It adds nothing to the dataset; I left it in place.
   - **The task's build command matched nothing:** `/root/il_data/mgs_train_1222/*` expands to the `il_gap_selection/`
     folder, not to the sessions, so the build wrote 0 examples. I moved that empty output to
     `/root/il_data/to_be_deleted/mgs_train_1222_empty_wrong_glob` and re-ran it on the sessions:
     `il_build_dataset --out /root/il_data/datasets/mgs_train_1222 /root/il_data/mgs_train_1222/il_gap_selection/*`
4. **Training:** both runs, one after the other, in the background. Each took about 2 min. `--save_every` worked, no crash.
5. **Hand-off:** copied the nodg run folder and the selection suite into this clone (see Results).
6. **dg pick:** checked that nothing was running, then started the exact command from the task at 13:41 CST.
   Watched the first ~13 min: see below.

## Results
- **Dataset** `/root/il_data/datasets/mgs_train_1222`: train **7618** examples (27 episodes), val **1156** (4), test **771** (3).
  Kept 9545 of 10051 usable ticks. **1 episode dropped** (506 ticks): it was the collision episode
  (`drop_collision_episodes: true`). Nothing else was dropped (obs/identity/duplicate counts are all 0).
- **mgs1222_dg_seed0** (`--residual`): best epoch **20**, stopped at epoch 71 (patience 50).
  - val: nll 0.904, top1 0.724, top1_at_switches 0.460, model_switch_rate 0.208 (chance 0.214, DynamicGap alone top1 0.574)
  - test: nll 0.612, top1 0.791, top1_at_switches 0.485
  - **DynamicGap cost weights: terminal 1.779, clearance 0.202**
  - ckpts: **3** (ep0020, ep0040, ep0060). ep0020 is also the best epoch, so it is probably the same model as `valbest`.
- **mgs1222_nodg_seed0**: best epoch **6**, stopped at epoch 57.
  - val: nll 0.790, top1 0.756, top1_at_switches 0.431, model_switch_rate 0.214
  - test: nll 0.559, top1 0.831, top1_at_switches 0.505
  - ckpts: **2** (ep0020, ep0040)
- Logs: `/root/il_data/models/mgs1222_{dg,nodg}_seed0.log`. Run folders: `/root/il_data/models/mgs1222_{dg,nodg}_seed0/`.
- **Hand-off for silverbolt:**
  - `ops/jazz/mgs1222/models/mgs1222_nodg_seed0/`: the whole run folder, 6.1 MB (model.pt md5 `ac2570ea24e039eee8a7c542f8dbd79d`,
    gap_scorer.json, result.json, history.csv, ckpts/ep0020 and ep0040 gap_scorer.json).
  - `ops/jazz/mgs1222/il_select_v1/`: the suite was new (it did not exist before). Contains `il_select_v1.yaml`
    (md5 94c1200e14408f8e767c5a97ce630fb0), 4 scenario jsons, 4 preview PNGs, the generator's `index.html`, and `md5.txt`.
    The suite has 4 stages (mixed_edge_0/1, route_scatter_0/1; 35 peds, path 15.6-17.1 m, timeout 180 s) x 2 episodes = 8.
    Container copies: `.../arena_bringup/configs/benchmark/suites/il_select_v1.yaml`, `.../worlds/gru_learn/scenarios/il_select_v1_*.json`,
    `/root/il_data/il_select_v1_preview/`.
- **dg pick (running):** **4 models (ep0020, ep0040, ep0060, valbest) x 8 episodes = 32 episodes.**
  Output `/root/il_data/evals/mgs1222_dg_pick/`, log `/root/il_data/evals/mgs1222_dg_pick.log`.
  - ep0020: launched 13:41:12 CST. The learned scorer loaded (`learned_gap_scorer: True`), all 8 episodes ran, and it
    finished 13:52:31 (about 11 min). **But move_base_flex crashed at the reset into the 8th episode** (see Problems).
    `run.yaml` records `planner_lost: true`, so that episode is not valid.
  - ep0040 launched 13:52:31 with a fresh move_base_flex.
  - **ETA:** about 11-12 min per model, so all done by about **14:27 CST (15:27 EST)**.

## Problems / needs
- **move_base_flex segfault during ep0020** (8th episode, route_scatter_1, about 3 s after its reset). Kernel log:
  `Dec 22 14:48:55 jazz kernel: mbf_costmap_nav[2745265]: segfault at 10 ip ...9de ... error 4 in libmbf_abstract_server.so`.
  This is a known, recurring MBF crash: 67 `mbf_costmap_nav` segfaults on jazz since Dec 1, nearly all at the same
  offset in `libmbf_abstract_server.so`. The previous one was Dec 21 12:30. It is not in libdynamic_gap.so (one older
  crash on Dec 16 was in libdynamic_gap.so). il_eval_model detected it and the pick carried on.
  - ep0020 therefore has at most 7 valid episodes. Aditya should take that into account when reading the pick result,
    or re-run that checkpoint.
- **Task's dataset command:** the glob should be `/root/il_data/mgs_train_1222/il_gap_selection/*`. Please fix it in
  future task templates.
- The empty stub session `2026-12-22_13-01-13` could be moved to `_discarded/` by Aditya (I left it).
- **Orphaned relay** pid 434806 from Dec 14 is still running (see step 1).
- Nothing was deleted. The only thing moved is the empty dataset, now in `/root/il_data/to_be_deleted/`.
