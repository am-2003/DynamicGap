# T019: better clips: hg_iwr_r14 weaving where the straight path to the goal is BLOCKED (no sims, read-only + ffmpeg)

Aditya: of the clips so far only the dgap_fail_06 "weaves through a 10-ped cluster" one is good; the others show a nearly
clear straight line to the goal. Find moments where the direct route really is blocked and the model has to weave.
No sims. Don't delete. Use the sessions + labelled videos from your exploration task (silverbolt T018 / jazz T022)
and, on silverbolt, T014's crowd_v1/v2 sessions too. Only stages ≤ 75 peds.

1. From the bags (odom + pedsim agents + goal), at every 0.1 s sample compute:
   - blocked = number of peds within 0.7 m of the straight segment from the robot to the goal, within the next 4 m along it
   - detour = angle between robot velocity and the direction to the goal
2. A "blocked weave" moment: blocked ≥ 2 for ≥ 1.5 s, during which the robot keeps moving (speed > 0.25 m/s), turns away
   from the direct line (detour ≥ 25° at some point), has NO contact (closest > 0.55 m) from 1 s before to 3 s after,
   and the episode ends at the goal. Score = max blocked × duration; rank all moments.
3. Look at a frame from the middle of each of the top 10 and drop any where the route is visibly clear anyway.
4. Make the best 5 clips: 8–15 s each (start ~2 s before the blockage), 720 px, < 4 MB, with a small label (stage, t).
   Put them in `~/ops_dynamicgap/ops/silverbolt/blocked_clips_hg_iwr_r14/` with a moments.csv (suite, stage, t start/end,
   max blocked, max detour, closest, one-line description).
5. Report the table and the clip list.
