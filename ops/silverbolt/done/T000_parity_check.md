# T000: parity check of this PC (read-only)
Status: done
When: 2026-12-13 15:39 on silverbolt

## Done
- Copied script into the share: `cp ops/parity_check.sh ~/il_share/parity_check.sh` (appears in container at `/root/share/parity_check.sh`).
- Ran it in the container: `docker exec il_aditya bash /root/share/parity_check.sh > ops/silverbolt/parity.txt 2>&1` (exit 0). Container hostname is `16deac3592d8`, ws `/root/arena_ws/src`.
- Appended host info under `## host` in parity.txt (docker images il-arena, `docker inspect` image+runtime, `nvidia-smi -L`).
- Saved the one qualifying diff (see Results). Nothing on the machine was changed.

## Results
- **Repos: 16.** arena/arena-rosnav (imitation_learning @ b9a337ace7), arena/evaluation (imitation_learning @ 039890086f), arena/simulation-setup (imitation_learning @ fc62229aea), arena/utils/{3rd-party-robot-packages, actionlib, flatland, mod_rto_scan, move_base_flex, navigation, pedsim_ros(global_path_custom_ped), stable-baselines3, unitree_ros}, extern/{ford_msgs, gazebo_ros_2Dmap_plugin, jackal}, planners/dynamic_gap (dagger @ 3cdf8f189c).
- **Modified files (2):**
  - `arena/arena-rosnav/.../task_generator_11312.yaml` — generated (`task_generator_*.yaml`), ignored per task; no diff saved.
  - `arena/arena-rosnav/task_generator/task_generator/constants.py` — diff saved to
    `ops/silverbolt/diffs/arena__arena-rosnav__task_generator__task_generator__constants.py.diff`.
    Only change: `Pedsim.VMAX` `lp("VMAX", 0.5)` → `lp("VMAX", 0.25)`. This is the expected local ped-speed edit.
- **ped_vmax line:** `VMAX = lp("VMAX", 0.25)` — correct (0.25).
- **projection_operator:** `true` (dgap_local_planner_params.yaml md5=9d7dd27dec, line 12). Other dgap params: gap_feasibility_check true, perfect_gap_models false, future_scan_propagation true, egocircle_prop_cheat false, Q 1.0, Q_f 0.05, integrate_maxt 5.0.
- **Environment:** Python 3.8.10, ROS noetic, torch 1.12.1+cpu.
- **Models:** aditya_ewan_r0_retrain_seed2 (md5 36c34f14b1, 4 files), aditya_ewan_hg_iwr_r14_seed0 (md5 5f37989ee5, 4 files) — both present.
- **Host:** image `ghcr.io/ivaros/il-arena:latest` (17336d383f83); il_aditya runs this image, runtime `runc`; GPU: NVIDIA GeForce RTX 5070 Ti.

## Problems / needs
- Nothing was fixed (read-only task). No action taken.
- **Scenario files mostly "missing":** of the 14 eval scenarios the script probes, only `smartgap_scenario1.json` (ba1e29401b) was found; the other 13 (0_50ped_middle_start_v2/3/4/6/7/8/10, smartgap_scenario3/5/6/7/8/11) report `missing`. May be normal (script probes a fixed list that may not match this suite's layout), but it should be compared against the other PC before any eval run to confirm the scenario set matches.
- **GPU present but container is CPU-only:** host has an RTX 5070 Ti, yet `il_aditya` uses the `runc` runtime (not `nvidia`) and torch is `1.12.1+cpu`. Consistent with CPU-based sim/inference, but flagging in case parity with the training setup expects GPU torch.
- Several `rto`/`rto_lab` robot yaml files hash to `d41d8cd98f` (empty-file md5) — likely intentional placeholders; noted only so the line-by-line compare against the other PC isn't misread as a diff.
- Line-by-line comparison against the other PC (jazz) still needs to be done by a human/next task — this report only captures silverbolt's fingerprint.
