# T024: pause the MGS 1222 checkpoint picks and upload all results to OneDrive
Status: done
When: 2026-12-22 21:20–21:31 EST on silverbolt

## Done
1. **Stop.** Round 2 (`mgs1222_nodg_s5_pick_r2`) was running, on model ep0040, the first of 4. Every running sim process belonged to it:
   il_pick_ckpt, il_eval_model, roslaunch, Xvfb :94 and ffmpeg.
   - Ran the task's pkill sequence. The pick log shows `20:20:20 ep0040: Ctrl+C, stopping the run (finished episodes are kept)`,
     then a KeyboardInterrupt traceback in il_pick_ckpt.
   - Xvfb :94 and ffmpeg were still running afterwards. Both were started by this pick and ffmpeg was writing `r2/ep0040/screen.mp4`.
     I stopped ffmpeg with `kill -INT`, so the mp4 is finalised (824 KB), then Xvfb with TERM.
   - `pgrep -af "roslaunch|il_eval|il_pick|Xvfb|ffmpeg|mgs1222"` now finds nothing.
   - Left running: the old orphan `move_base_legacy_relay.py` (pid 1663454, from 14 Dec, already reported in T021/T023), and a
     `dbus-launch`/`dbus-daemon` pair started with this run, probably by rviz. Neither is a sim and neither matches the stop list.
2. **Report-only: not run.** No model finished. ep0040 was stopped mid-run, and il_eval_model was interrupted before its report step,
   so there is no `run.yaml`, `metrics.csv` or `summary.csv` in r2. il_pick_ckpt `--report-only` needs summary.csv, and
   il_eval_model `--report-only` needs run.yaml. il_pick_ckpt `--report-only` would also have overwritten
   `models/mgs1222_nodg_s5_seed0/picked/` (round 1's pick).
   Instead I computed ep0040's partial metrics read-only from its bag with `il_eval.episode_metrics`, printed to stdout. Nothing was written.
3. **Collect.** Created `/root/share/mgs1222_results_silverbolt/` (host `~/il_share/mgs1222_results_silverbolt/`).
   The container has no rsync, so I used `find ... ! -size +209715200c -exec cp -p --parents`, then chowned the new folder to 1000:1000.
   - Copied: `evals/mgs1222_nodg_pick`, `mgs1222_nodg_s5_pick`, `mgs1222_nodg_s5_pick_r2` and their `.log` files, plus
     `models/mgs1222_nodg_seed0` and `models/mgs1222_nodg_s5_seed0`.
   - 812 of 823 source files copied. Byte totals match the source minus the skipped files.
   - Wrote `README.md`. It covers the folders, settings, skipped files, the T021 pick table, the round-1 table and the partial round-2 table.
4. **Upload.** `rclone --config ~/aditya_rclone.conf copy ~/il_share/mgs1222_results_silverbolt gtonedrive:mgs1222_results/silverbolt/`
   finished with rc=0. Before the upload, `mgs1222_results/` held only `jazz/`.

## Results
- **Upload verified:** `rclone size` gives 813 objects and 2451117908 bytes (2.283 GiB) for both remote and local.
  `rclone check --size-only` found 0 differences and 813 matching files (812 data files + README).
- **Partial round 2** (il_select_v1_x10, planned 4 models x 40 episodes): only ep0040 ran. ep0030, ep0100 and ep0025 never started.

  | model | finished eps | valid | goals | collision eps | contacts |
  |---|---|---|---|---|---|
  | ep0040 | 24 / 40 | 24 | 24 | 9 | 33 |

  Per stage: mixed_edge_0 1/10 collision episodes, mixed_edge_1 5/10, route_scatter_0 4/4 finished. The 4th stage was not reached.
  Episode 24 was aborted by the stop and is not counted. With it included, the totals are 25 eps, 24 goals, 10 collision eps and 41 contacts.
- No round-2 pick was made. `models/mgs1222_nodg_s5_seed0/picked/` is still round 1's ep0040.
- **Skipped (over 200 MB), all `session_0.bag`, still on silverbolt in `/root/il_data/evals/`:**
  - `mgs1222_nodg_pick/`: ep0020 (251 MB), valbest (259 MB)
  - `mgs1222_nodg_s5_pick/`: ep0010 (229), ep0020 (231), ep0035 (239), ep0045 (246), ep0065 (260), ep0080 (223), ep0095 (229), valbest (240)
  - `mgs1222_nodg_s5_pick_r2/ep0040/` (444 MB)
- Settings confirmed: VMAX 0.25 (`constants.py:214`), `projection_operator: false`, dynamic_gap `mgs_bc` 4734b48.
- Silverbolt only has `nodg` models and picks. There are no `dg` runs here.

## Problems / needs
- None blocking. Nothing deleted, no new sim started, nothing running in il_aditya except the orphans noted above.
- The 11 bags over 200 MB are not on OneDrive. If they are wanted, they need a separate upload.
