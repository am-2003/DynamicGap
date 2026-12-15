# T013: two side-by-side videos for sg7 (BC vs IWR), upload to GT OneDrive

Approved by Aditya. Do not start sims; ffmpeg + rclone copy only. Don't delete or move anything.
Folders: `~/il_share/evals/pedsim_vmax0.25_projop_off/repeat_sg7_35ped_shelves_{base_bc,hg_iwr_r14}/<chunk>/...`

Pairs (same chunk number and episode index in both models):
- A "IWR better": chunk05, episode 8 (BC 11 contacts, closest 0.41 m, 73.5 s; IWR 0 contacts, 0.59 m, 63.0 s)
- B "BC better":  chunk10, episode 6 (BC 0 contacts, 0.72 m, 52.0 s; IWR 14 contacts, 0.23 m, 68.0 s)

1. For each pair, find both `videos/epNN_il_eval_sg7_35ped_shelves.mp4` and the matching metrics.csv rows;
   confirm contacts / time match the numbers above. Confirm both episodes had the same start: same robot start, goal
   and pedestrian spawns (compare the chunk suite / scenario JSON / episodes.csv seed for that episode). If a pair does
   NOT share the same start, say so and do not make that video.
2. Make `sg7_A_iwr_better.mp4` and `sg7_B_bc_better.mp4` in `~/il_share/review_sg7_vmax025/`:
   BC left, IWR right (`hstack`, pad the shorter clip with its last frame), H.264 CRF 23 `-preset veryfast`, max 1920 px wide.
   Burn in a top label on each side: "Base BC: N contacts, closest X m, T s" / "HG-IWR r14: ...", and a small footer
   "sg7, 35 peds, shelves | ped speed 0.25, safety filter off | chunk C ep E".
   Check each output with ffprobe (duration, size) and grab one frame per video to `..._frame.png` to check labels are readable.
3. Upload: `rclone --config ~/aditya_rclone.conf copy ~/il_share/review_sg7_vmax025 gtonedrive:il_sg7_review_pedsim_vmax0.25_2026-12-15`
   (find the right config/remote if that one fails; never use anyone else's credentials). List the remote after.
4. Also copy the two `_frame.png` files to `~/ops_dynamicgap/ops/silverbolt/export_vmax025/` so they reach the repo.
Report: pair checks, file sizes/durations, the remote listing.
