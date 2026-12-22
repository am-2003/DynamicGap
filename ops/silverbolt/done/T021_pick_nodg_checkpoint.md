# T021: pick the nodg checkpoint in closed loop on il_select_v1
Status: done (pick started and running; left running as instructed)
When: 2026-12-22 15:03–15:13 EST on silverbolt

## Done
- `git pull`: already up to date. Host md5s: `md5sum -c md5.txt` all OK; model.pt `ac2570ea24e039eee8a7c542f8dbd79d` OK.
- Rule 2 check: `run_campaign.sh il_aditya status` said "nothing running"; no roslaunch/il_eval/rosmaster/gzserver in the container.
  - One stale orphan is still there: `move_base_legacy_relay.py` (pid 1663454, started 2026-12-14 23:46, PPID 1,
    `ROS_MASTER_URI=http://127.0.0.1:11312/`), left over from the 14 Dec hg_iwr campaign. It has no master and the pick uses 11311.
    I left it alone.
- Install: none of the targets existed beforehand, so nothing was overwritten.
  - `il_select_v1.yaml` -> `.../arena_bringup/configs/benchmark/suites/`
  - 4 × `il_select_v1_*.json` -> `.../worlds/gru_learn/scenarios/`
  - `mgs1222_nodg_seed0/` -> `/root/il_data/models/mgs1222_nodg_seed0/` (model.pt, gap_scorer.json, history.csv, result.json,
    ckpts/ep0020/gap_scorer.json, ckpts/ep0040/gap_scorer.json)
  - md5s checked inside the container: the yaml and all 4 jsons match md5.txt, and model.pt matches `ac2570ea…`.
- Started the pick at **2026-12-22 15:03:23 EST** with the exact command from the task (`docker exec -d`, `IL_DRIVE_REMOTE` unset).
  The container clock is 1 h behind the host, so its logs show 14:03.

## Results
- il_pick_ckpt called `il_eval_model` with 3 models: ep0020, ep0040 and valbest (= the run root), 8 episodes each, on display :94.
- `ep0020/launch.log` shows `/learned_gap_scorer: True` and `learned_gap_scorer_path: /root/il_data/mod...`.
- Episodes are running. By 15:11 (8 min after start), ep0020 episodes 0–4 had finished and episode 5 had begun
  (mixed_edge_0, then later scenarios). That is about 1.5 min of wall time per episode.
- **ETA:** 24 episodes plus 3 launches is roughly 40–45 min, so it should finish around **15:45–15:50 EST**.
- Outputs: `/root/il_data/evals/mgs1222_nodg_pick/` (per-model folders), log `/root/il_data/evals/mgs1222_nodg_pick.log`.

## Problems / needs
- No move_base_flex segfault in the first 8 min: no "process has died" for mbf in launch.log. `dmesg` is not readable
  without sudo, so I could not check the kernel log.
- Odd but harmless so far: `ep0020/launch.log` contains two roslaunch bring-ups.
  - The first one failed: `task_generator` raised `ServiceException: service [/start_model_visualization] returned no response`,
    then rviz died (exit -6, no GL as expected), and `REQUIRED process [master] has died` (exit -15).
  - A second bring-up (log line 428) came up cleanly, and the episodes run on it.
  - It looks like il_eval_model retried the launch. Worth checking whether ep0040 and valbest also need a retry.
    That adds about a minute each and nothing else.
- About 24 `XmlRpcClient::writeRequest: Connection refused` lines appear during node startup. These are normal here:
  older launch logs (e.g. `hg_iwr_r14_explore/*/launch.log`) have 48 each.
- Videos will be black, as expected (no GL).
- Pedsim VMAX was not checked in this task (T020 already matched it to jazz).
