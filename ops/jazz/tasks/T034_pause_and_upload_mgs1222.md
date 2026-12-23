# T034: pause the MGS 1222 checkpoint picks and upload all results to OneDrive

Context (Aditya): pause this line of work for now (the eval environments turned out too easy for DynamicGap; next is
replicating Ewan's summer MGS-vs-DG result). Aditya asked to stop the running picks and put the results on the drive.
Aditya authorised stopping the run and the upload.

1. **Stop** whatever MGS 1222 pick is running (round 2: `/root/il_data/evals/mgs1222_dg_s5_pick_r2`; if the round-2
   task never started it, nothing to stop). Only stop processes whose command line contains `mgs1222` or that il_pick_ckpt
   started (its il_eval_model, roslaunch, Xvfb, ffmpeg):
   `docker exec il_aditya pkill -INT -f il_pick_ckpt; docker exec il_aditya pkill -INT -f il_eval_model; sleep 20; docker exec il_aditya pkill -INT -f benchmark_resume:=true; docker exec il_aditya pkill -f roslaunch`
   then confirm nothing is left (`pgrep -af "roslaunch|il_eval|il_pick|Xvfb|ffmpeg"`). If anything else (not mgs1222) is running, leave it and report.
   Then run `il_pick_ckpt ... --report-only` on the round-2 folder if it has any finished model, and report the table (partial is fine; say how many episodes each model got).
2. **Collect** into `/root/share/mgs1222_results_jazz/` (cp, never mv; skip anything over 200 MB and list it):
   - every `/root/il_data/evals/mgs1222_*` folder and its `.log` (summary.csv, metrics.csv, run.yaml, launch logs, per-episode videos if present)
   - every `/root/il_data/models/mgs1222_*` folder and its `.log` (model.pt, gap_scorer.json, result.json, history.csv, ckpts/, picked/)
   - `/root/il_data/datasets/mgs_train_1222/`, the demo sessions `/root/il_data/mgs_train_1222/` (bag included unless over 1 GB; then list it), suites `mgs_train_1222.yaml`, `il_select_v1*.yaml` and the 4 `il_select_v1_*.json` scenarios
   - a `README.md`: what each folder is (training runs dg = with DynamicGap cost, nodg = without; picks = closed-loop checkpoint selection on il_select_v1; s5 = checkpoint every 5 epochs; r2 = round 2, stopped early), settings (non-compliant peds, VMAX 0.25, projection_operator false, dynamic_gap mgs_bc), and the round-1 and partial round-2 tables.
3. **Upload**: `rclone --config ~/aditya_rclone.conf copy <host path of that folder> gtonedrive:mgs1222_results/jazz/` (snap rclone on silverbolt).
   Never sync/move/delete. Verify with `rclone ... size` that the remote matches the local size. Report the total size and file count.

Delete nothing. Start no new sim.
