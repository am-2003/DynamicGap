# T017: run plain DynamicGap on il_crowd_v1 and score it

Approved by Aditya ("test on jazz with plain dynamic gap"). One run of the 16-stage suite, then score.
Rules: one sim at a time; don't delete files; don't touch anything else.

1. Check nothing is running (`docker exec il_aditya pgrep -af "roslaunch|il_eval|rviz"`). If something is, stop: needs-human.
2. `DISPLAY=:1 xhost +local:root` (find the display like before).
3. Launch detached, recording the session the same way you did for the DynamicGap baseline on il_kept_v2
   (`/root/il_data/dgap_baseline_kept_v2`: same record args, so score_positions.py works), plain DynamicGap
   (no man_gap, no learned model), suite `il_crowd_v1.yaml`, `ped_vmax:=0.25`, log
   `/root/il_data/il_crowd_v1_dgap_launch.log`, data under `/root/il_data/dgap_crowd_v1/`.
4. Wait for it to finish all 16 stages (up to ~50 min; 180 s timeout each). Check every few minutes; if the
   sim dies (move_base_flex exit -11 or anything else), note which stage, and do NOT restart: score what exists.
   Also note sim speed at the 150-ped stages: real-time factor or sim-time vs wall-time per episode.
5. Score with distance-based contact (score_positions.py, 0.55 m centre distance = contact, as before).
   Per stage: peds, layout, outcome (goal / timeout / crash), time to goal, contacts, contact time (s),
   closest ped distance, collision-free success (goal reached AND 0 contacts).
   Then per ped count: collision-free successes out of 4.
6. Stop the sim cleanly when done (`pkill -INT -f benchmark_resume:=true`), confirm nothing left running.
7. Report the table, the per-count summary, sim speed, anything odd seen (peds stuck, spawn overlaps,
   robot spawning inside a crowd).
