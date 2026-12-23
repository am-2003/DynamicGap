# T034: pause the MGS 1222 checkpoint picks and upload all results to OneDrive
Status: done
When: 2026-12-22 21:23 EST on jazz

## Done
- **Stopped round 2** (`mgs1222_dg_s5_pick_r2`): ran the task's pkill sequence (il_pick_ckpt, il_eval_model, benchmark_resume roslaunch, roslaunch).
  The pick's ffmpeg (writing `.../mgs1222_dg_s5_pick_r2/ep0005/screen.mp4`) and its `Xvfb :91` were still alive afterwards. I sent ffmpeg SIGINT so it could finalize the mp4, then stopped `Xvfb :91`.
  After that, `pgrep -af "roslaunch|il_eval|il_pick|Xvfb|ffmpeg"` shows only `Xvfb :95` (see Problems).
- **`il_pick_ckpt ... --report-only`** on the round-2 folder fails: `FileNotFoundError: .../mgs1222_dg_s5_pick_r2/summary.csv`. No model finished, so there is nothing to rank (details under Results).
  I did not run `il_eval_model --report-only`. ep0005 has no `run.yaml`, so it would only have written an empty summary.csv.
- **Collected** everything into `/root/share/mgs1222_results_jazz/` (host `~/aditya_il_share/mgs1222_results_jazz/`) with `cp -p --parents`. Nothing was moved or deleted. Contents:
  `evals/mgs1222_{dg_pick,dg_s5_pick,dg_s5_pick_r2}` + .logs, `models/mgs1222_{dg,nodg,dg_s5,nodg_s5}_seed0` + .logs,
  `datasets/mgs_train_1222/`, `mgs_train_1222/` (demo sessions, including the 410 MB bag), `suites/` (mgs_train_1222.yaml, il_select_v1.yaml,
  il_select_v1_x10.yaml), `scenarios/` (the 4 il_select_v1_*.json), and `README.md` (folder meanings, settings, training table, dg pick, round-1 table, round-2 status).
- **Uploaded**: `rclone copy ~/aditya_il_share/mgs1222_results_jazz gtonedrive:mgs1222_results/jazz/`, exit 0.

## Results
- **Round 2 (partial, no table):** only ep0005 ran. It started 38 of its 40 episodes (episodes 0-37, 18:48-20:09), but
  **move_base_flex segfaulted at 19:05** (`[rto/move_base_flex-5] process has died [... exit code -11 ...]`). il_eval_model logged
  `ep0005: move_base_flex is gone, the remaining episodes are not valid`, so roughly an hour of episodes after 19:05 is invalid.
  ep0010, ep0015 and ep0085 ran 0 episodes. The round-1 TOP4 ranking (ep0005, ep0010, ep0015, ep0085) remains the last valid result.
- **Upload verified:** remote and local both show **934 files, 6,010,963,113 bytes (5.598 GiB)**. `rclone check --size-only` reports 0 differences.
- **Not copied (over 200 MB, still on jazz in /root/il_data):**
  - evals/mgs1222_dg_pick/valbest/.../dgap_26-12-22_14-12-12_il_select_v1_035p_mixed_edge_0/session_0.bag (257 MB)
  - evals/mgs1222_dg_pick/ep0060/.../dgap_26-12-22_14-00-13_il_select_v1_035p_mixed_edge_0/session_0.bag (228 MB)
  - evals/mgs1222_dg_s5_pick/ep0050/.../dgap_26-12-22_16-02-17_il_select_v1_035p_mixed_edge_0/session_0.bag (214 MB)
  - evals/mgs1222_dg_s5_pick/ep0030/.../dgap_26-12-22_15-28-50_il_select_v1_035p_mixed_edge_0/session_0.bag (210 MB)
  - evals/mgs1222_dg_s5_pick_r2/ep0005/.../dgap_26-12-22_18-48-27_il_select_v1_035p_mixed_edge_0/session_0.bag (1.03 GB)
- Container dynamic_gap is on branch `mgs_bc` @ 4734b48 (the rules header says `dagger`).

## Problems / needs
- A stray **`Xvfb :95 -screen 0 1400x1050x24`** (pid 1840677, started Mon Dec 21 11:58, parent gone) is still running in il_aditya. It is not mgs1222 or il_pick, so I left it alone. It is harmless but could be stopped if nobody needs it.
- Round 2 was already broken by the 19:05 move_base_flex segfault. move_base_flex has crashed in earlier picks too (T031, and the shortened runs in round 1). It should be investigated before more closed-loop picks.
- No new sim was started. The container is idle apart from `Xvfb :95`.
