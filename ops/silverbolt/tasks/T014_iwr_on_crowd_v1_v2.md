# T014: HG-IWR r14 on il_crowd_v1 and il_crowd_v2 (recorded), in parallel with jazz's DynamicGap runs

Approved by Aditya ("run a couple of iwr", "split between jazz and silverbolt"; he is away, run unattended).
Rules: one sim at a time on this PC; don't delete files; don't touch the finished campaign data.

A. Set up the two suites here, identical to jazz's:
1. Get `il_tools/il_crowd_scenarios` at TWO commits from GitHub (am-2003/DynamicGap, raw URLs):
   228eba0 (used for v1) and c6bed17 (used for v2). Put them in the container as
   `/root/il_data/tools/il_crowd_scenarios_228eba0` and `..._c6bed17` (chmod +x). Read them first.
2. v1: `il_crowd_scenarios_228eba0 --name il_crowd_v1 --map gru_learn --map-yaml <gru_learn worlds/gru_learn/map/map.yaml> --peds 50,75,100,150 --layouts cross,oncoming,cluster,mixed --variants 1 --path-len 14 --timeout 180 --seed 0`
   v2: `il_crowd_scenarios_c6bed17 --name il_crowd_v2 --map gru_learn --layouts scatter --peds 50,75,100,150 --variants 2 --path-len 14 --timeout 180 --seed 0`
   Jazz's v1 table (must match exactly, stage / placed / len): 050p cross 50 13.5, oncoming 50 15.0, cluster 50 14.6,
   mixed 50 12.7; 075p all 75 (same lengths); 100p cluster 83, oncoming 99, cross 100, mixed 100; 150p cluster 126,
   oncoming 135, cross 150, mixed 150. If it differs, stop: failed (different map or code).
   Write md5sums of all scenario JSONs and both suite files into the report (jazz will report its own; they must match).
3. Check VMAX 0.25 and projection_operator false (as T005/T010).

B. Run, each suite once (v1 then v2):
1. Video: the eval RViz here crashes without GL (black videos). Record on an Xvfb display :95 with software GL instead:
   `Xvfb :95 -screen 0 1400x1050x24` in the container, then a second RViz there with `IL_SOFTWARE_GL=1` (LIBGL_ALWAYS_SOFTWARE=1)
   and ffmpeg x11grab of :95, the way `record_view.sh ... second` does it (script in the repo:
   il_tools/snapshot_envs/scripts/video_kept_v2/record_view.sh on branch snapshot_tool). After 60 s grab one frame
   and check it is not black. If it stays black, run without video and say so.
2. Model `/root/il_data/models/aditya_ewan_hg_iwr_r14_seed0` (checksum 5f37989ee5), with `il_eval_model` on the suite
   (1 episode per stage), out `/root/il_data/iwr_crowd_<v1|v2>/`, recording the session so il_eval metrics.csv exists.
   If the sim dies, note the stage, go on; do not restart.
3. Score per stage from metrics.csv: outcome, time, contacts, contact time, closest ped, collision-free success
   (goal and 0 contacts); per ped count collision-free counts.
4. Video deliverables (if video worked): labelled mp4 (CRF 26, 1280 px) in `~/il_share/iwr_crowd_<v>/`, upload
   `rclone --config ~/aditya_rclone.conf copy` to `gtonedrive:il_crowd_<v>_iwr_2026-12-18/` (video only);
   one still per stage (960 px JPEG) + `highlight.mp4` (worst contact or closest pass, 20-30 s, 720 px, < 8 MB) in
   `~/ops_dynamicgap/ops/silverbolt/crowd_<v>_iwr_stills/`.
5. Leave nothing running. Report: md5s, tables, video check result, files, OneDrive listing.
