# T019: hg_iwr_r14 clips where the straight path to the goal is BLOCKED (no sims)
Status: done
When: 2026-12-21 08:45–10:06 EST on silverbolt

## Done
- **Pre-checks.** Nothing was running: campaign status said "nothing running", and pgrep found no roslaunch or il_eval. I ran no sims. I read the bags and used ffmpeg only.
- **Sources (bags).** I used the T018 sessions for il_kept_v2, il_dgap_fail_v2 and il_snapshots_v2 (all 35/50 peds), and the T014 sessions for il_crowd_v1 and il_crowd_v2.
  From those I kept only the stages with ≤ 75 peds: v1 eps 0–7 and v2 eps 0–3. v1 ep8 (83 peds placed) and everything ≥ 100p were excluded.
- **Scorer.** `tools/t019_blocked.py` runs in the container from `/root/il_data/tools/`. It reads `/rto/odom`, `/pedsim_simulator/pedsim_agents_data`, and the goal from the episode reset events.
  At every 0.1 s sample it computes:
  - **blocked**: peds whose centre is within 0.7 m of the robot→goal segment, over the first min(4 m, goal distance) along it.
  - **detour**: the angle between the robot's velocity (odom displacement over ±0.25 s) and the direction to the goal.
  - **speed** and **closest ped**.

  A moment needs all of the following:
  - blocked ≥ 2 held for ≥ 1.5 s, with gaps of ≤ 0.2 s bridged;
  - speed > 0.25 m/s at **every** sample of the window;
  - detour ≥ 25° at some sample;
  - closest > 0.55 m from 1 s before the window to 3 s after it;
  - an episode that ended at the goal (final odom within 1.1 m, the T016 rule).

  Score = max blocked × duration. Results are in `/root/il_data/hg_iwr_r14_blocked/`: per-sample `ts_<suite>.csv`, `episodes.csv` and `moments_all.csv`.
- **Frame check.** `tools/t019_clips.py frames` saves the start, mid and end frame of each passing moment from the raw RViz recording (screen.mkv).
  The video time comes from the sim→wall mapping of the episode events, the same as in T018. In these frames the yellow arrow is robot→goal and the teal arrow marks the goal.
- **Clips.** `tools/t019_clips.py clips` cuts from the raw screen.mkv. Each clip starts 2 s of sim time before the blockage, or at the episode reset when the blockage starts at t < 2 s,
  and ends about 2.5 s of sim time after it. Clips are 720×540 and CRF 24, with a label (stage, suite, episode, sim t span) and a yellow "straight path to goal blocked – up to N peds" tag while the path is blocked.

## Results
117 runs had blocked ≥ 2 for ≥ 1.5 s. **9 pass all the rules**, so the "top 10" is these 9. All 9 frames show peds sitting on the robot→goal arrow, so **none were dropped as visibly clear**.
#5 is the weakest: its blockers are 3–4 m ahead.
| # | suite / stage (type) | t s | dur s | max blocked | max detour° | min speed m/s | closest m | score | episode contacts | clip |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | snapshots_v2 ep9, snapshots_v2_09 (v4) | 0.3–4.4 | 4.2 | 5 | 137 | 0.40 | 0.96 | 21.0 | 2 (elsewhere) | clip1 |
| 2 | kept_v2 ep0, snapshots_v2_27 (smartgap6, shelves) | 6.4–12.0 | 5.7 | 3 | 127 | 0.33 | **0.553** | 17.1 | 1 | clip2 |
| 3 | dgap_fail_v2 ep7, dgap_fail_v2_07 (v8) | 0.7–3.0 | 2.4 | 5 | 34 | 0.71 | **0.554** | 12.0 | 2 | clip3 |
| 4 | snapshots_v2 ep11, snapshots_v2_11 (v4) | 5.5–9.9 | 4.5 | 2 | 63 | 0.56 | 0.78 | 9.0 | 0 (collision-free) | clip4 |
| 5 | dgap_fail_v2 ep2, dgap_fail_v2_02 (v4) | 0.4–2.8 | 2.5 | 2 | 94 | 0.48 | 1.14 | 5.0 | 1 | – |
| 6 | snapshots_v2 ep38, snapshots_v2_38 (smartgap8, shelves) | 3.2–5.6 | 2.5 | 2 | 50 | 0.74 | 0.67 | 5.0 | 0 (collision-free) | clip5 |
| 7 | crowd_v2 ep0, 050p_scatter_0 | 21.3–23.2 | 2.0 | 2 | 114 | 0.45 | 1.12 | 4.0 | 1 | – |
| 8 | snapshots_v2 ep0, snapshots_v2_00 (v2) | 15.7–17.3 | 1.7 | 2 | 42 | 0.72 | 0.59 | 3.4 | 0 (collision-free) | – |
| 9 | kept_v2 ep13, dgap_fail_v2_06 (v6) | 12.6–14.0 | 1.5 | 2 | 58 | 0.65 | 0.82 | 3.0 | 0 (collision-free) | – |

"closest" is the minimum from 1 s before the window to 3 s after it. "Episode contacts" uses the T018 0.55 m rule; the contacts are outside this window.

**Clips** are in `ops/silverbolt/blocked_clips_hg_iwr_r14/`. Each is 720 px and well under 4 MB.
#5 and #6 tied at score 5.0, and I took #6 because its blockers are right beside the robot.
- `clip1_il_snapshots_v2_09_t0.3.mp4`: 11.8 s, 0.91 MB. 5 peds sit on the goal line from the start, and the robot swings away and goes round them.
- `clip2_il_snapshots_v2_27_t6.4.mp4`: 11.2 s, 0.67 MB. In the shelf corridor the goal is 3.7 m away behind 3 peds; the robot backs off up-left and goes round.
- `clip3_il_dgap_fail_v2_07_t0.7.mp4`: 9.2 s, 0.71 MB. A 5-ped cluster sits on the goal line, and the robot swings left round it at full speed.
- `clip4_il_snapshots_v2_11_t5.5.mp4`: 15.0 s, 1.01 MB. The robot steers up and around 2 blocking peds; the episode is collision-free.
- `clip5_il_snapshots_v2_38_t3.2.mp4`: 9.1 s, 0.60 MB. Shelves; the robot goes diagonally round a ped that sits on the goal line beside it; the episode is collision-free.

Also in that folder:
- `moments.csv`: the 9 moments with suite, stage, t start/end, max blocked, max detour, closest, a one-line description and the clip name.
- `moments_all.csv`: all 117 runs, with the rule each one failed.
- `episodes.csv`, `clips_index.csv`, `strips/` (start/mid/end strip per moment) and `tools/`.

The individual frames are in `~/il_share/hg_iwr_r14_blocked/frames/`.

## Problems / needs
- **Few strong moments.** Only 9 pass, and most are short (1.5–5.7 s) with max blocked 2–5. Nothing from il_crowd_v1 passes: its 50p and 75p blockages always end in contact (closest 0.01–0.4 m).
  The nearest misses fail on one rule each:
  - crowd_v1 075p_cross_0 t 153–158, max blocked 8, closest 0.565 m. The episode timed out.
  - snapshots_v2_13 ep13 t 0.6–5.9, blocked 4. The robot slowed to 0.10 m/s.
  - dgap_fail_v2_06 ep6 t 0.5–3.8, blocked 5. Closest was 0.484 m.
- **Clips 2 and 3 graze the contact line** (closest 0.553 and 0.554 m). They pass the > 0.55 m rule, but they will look like near-touches. If that matters, the next candidates are #9
  (dgap_fail_v2_06 again, collision-free) and #5.
- The clips play at recording speed: the sim ran at about 0.6× real time, so 1 sim s is 1.1–1.7 s of video. The label gives sim time.
- "blocked" counts peds only, not shelves.
- Nothing was deleted. Empty scratch folders went to `blocked_clips_hg_iwr_r14/_discarded/`, and nothing is left running.
