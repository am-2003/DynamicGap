# T022: round 1 of the nodg_s5 checkpoint pick (21 candidates x 8 episodes on il_select_v1)
Status: done (pick started and running; finishes later)
When: 2026-12-22 16:12–16:24 EST on silverbolt

## Done
- `git pull` of the ops clone: already up to date. Nothing was running (campaign status "nothing running", no roslaunch/il_eval/il_pick processes).
  T021's pick (`mgs1222_nodg_pick`) had already finished (picked ep0040), so there was no wait.
- il_tools updated in `/root/arena_ws/src/planners/dynamic_gap`: fast-forward c2e7ace -> **4734b48** ("il_pick_ckpt: --min-valid (drop crash-shortened runs), contact time as tie-break"). Also includes 8cf4534 (`--only`, eval plan `mgs1222_heldout.yaml`). No local changes in the tree.
- Re-ranked T021 with `--report-only` (table below).
- Installed `ops/jazz/mgs1222/models/mgs1222_nodg_s5_seed0/` -> `/root/il_data/models/mgs1222_nodg_s5_seed0/` (`docker cp`; the target did not exist before).
  model.pt md5 `8e42685b663c449f3b7064b741d62302` (matches). `ckpts/` has 20 folders, ep0005..ep0100, each holding a gap_scorer.json (same layout as T021).
- Started the pick at **16:12:40 EST** (container log clock 15:12:41) with the exact command from the task. Output: `/root/il_data/evals/mgs1222_nodg_s5_pick`, log: `/root/il_data/evals/mgs1222_nodg_s5_pick.log`.

## Results
- T021 re-rank (mgs1222_nodg_seed0, il_select_v1, fixed code):
  ```
  left out valbest: 2 valid episodes < --min-valid 6
  rank model collision_eps/valid contact_s/ep goal_reached
    1 ep0040     6/8   9.77 8
    2 ep0020     8/8   8.71 8
  picked ep0040 -> /root/il_data/models/mgs1222_nodg_seed0/picked
  ```
  The pick is still ep0040. valbest is now left out (2 valid episodes) instead of ranking 3rd.
- nodg_s5 pick progress: ep0005 finished 8 episodes in 9 min 21 s (launched 15:12:41, completed 15:22:02 container time). ep0010 launched at 15:22:03.
- ETA: 21 models x ~9.4 min ≈ 3.3 h, so it should finish around **19:30 EST** (host time).
- The ep0005 launch.log contains 6 Tracebacks (pedsim_agents wait_for_message, mbf move_base_legacy_relay, task_generator during shutdown), 48 XmlRpc "Connection refused" lines and an rviz OGRE GL assertion. T021's ep0020 log has the same counts (6 / 48), so this is the normal shutdown noise, not a new failure.

## Problems / needs
- None. Leave it running. Check the ranking table at the end of the log once it finishes (~19:30 EST).
