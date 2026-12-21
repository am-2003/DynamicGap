# T023: better clips: base_bc weaving where the straight path to the goal is BLOCKED
Status: done
When: 2026-12-21 ~08:40–09:05 EST on jazz

## Done
- No sims were started. I only read the T022 base_bc sessions and videos and ran ffmpeg in `il_aditya`.
  - The sessions are `/root/il_data/base_bc_explore/<suite>/il_gap_selection/dgap_*`, for suites il_crowd_v1 (≤75p stages), il_crowd_v2 (≤75p), il_kept_v2 and il_dgap_fail_v2. All stages are ≤ 75 peds.
  - Silverbolt's T014 crowd sessions are not on jazz, so they are not included.
- `blocked.py` reads `/rto/odom`, the pedsim agents and the episode goal. At every 0.1 s sample (from reset + 0.3 s) it computes:
  - **blocked**: peds within 0.7 m of the robot→goal segment, at 0 < along ≤ min(4 m, distance to goal).
  - **detour**: the angle between the robot velocity and the goal direction. Velocity is taken from position over ±0.2 s, in the world frame.
  - **speed** and **closest** (robot–ped centre distance).
- Moment definition:
  - A maximal stretch where every sample has blocked ≥ 2, speed > 0.25 m/s, and no contact sample (≤ 0.55 m) from t − 1 s to t + 3 s. This is the same as requiring no contact from 1 s before to 3 s after the stretch.
  - Dips of ≤ 0.3 s where blocked falls below 2 are merged.
  - The stretch must also last ≥ 1.5 s, reach max detour ≥ 25°, and be in an episode that ends at the goal.
  - Score = max blocked × duration.
  - The first pass applied the conditions to whole blocked runs and found only 7 moments. The long crowd_v1 blockages each contain a stop or contact somewhere, so I switched to sub-windows: 55 blocked runs, **17 moments pass**.
- Frame check: I looked at a mid-moment frame for each of the top 10. In the RViz view, the pale-yellow line points to the goal.
  - **Dropped #5** (dgap_fail_v2_02): only 2 peds at the edge of the line, and the robot mostly heads along it.
  - **Dropped #10** (snapshots_v2_22): one ped trail on the line, with a mild 36° detour.
- Clips: `make_clips.py`.
  - Window = 2 s before the blockage to max(3 s after, start + 8 s), trimmed so the clip itself contains no contact.
  - Played at sim real time (the speed-up is in the label). 720x540, H.264.
  - Top label: stage, t range, blockage t, speed-up. Bottom label: max blocked, detour, closest.
  - #4 (75p cross) has only 5.9 s contact-free (a deep 0.105 m contact follows), so I skipped it and used #6 instead.
  - #8 and #9 are at t = 0.3, with no lead-in and only 8 s / 4.4 s contact-free, so they were not clipped.
  - My first render had clip windows that ran into contacts outside the moment window. I moved it to `_discarded/clips_v1_contacts_in_window` in the container, not deleted.

## Results
Ranked moments (top 10; all 17 are in `moments.csv`):
| # | suite | stage | t s | max/mean blocked | max detour ° | closest m | score | check |
|---|---|---|---|---|---|---|---|---|
| 1 | kept_v2 | snapshots_v2_09 | 1.6–13.0 | 4 / 2.3 | 77 | 0.65 | 45.6 | clip |
| 2 | crowd_v1 | 050p_cross_0 | 14.5–20.7 | 7 / 4.3 | 100 | 0.55 | 43.4 | clip |
| 3 | dgap_fail_v2 | dgap_fail_v2_03 | 1.1–6.3 | 4 / 2.4 | 110 | 0.95 | 20.8 | clip |
| 4 | crowd_v1 | 075p_cross_0 | 14.2–16.2 | 6 / 3.7 | 42 | 0.57 | 12.0 | blocked, but too short a contact-free window |
| 5 | dgap_fail_v2 | dgap_fail_v2_02 | 0.4–6.4 | 2 / 2.0 | 61 | 1.07 | 12.0 | dropped (route nearly clear) |
| 6 | dgap_fail_v2 | dgap_fail_v2_01 | 9.1–14.7 | 2 / 2.0 | 104 | 0.55 | 11.2 | clip |
| 7 | crowd_v1 | 050p_mixed_0 | 11.3–14.5 | 3 / 2.2 | 57 | 0.74 | 9.6 | clip |
| 8 | crowd_v1 | 075p_cluster_0 | 0.3–3.1 | 3 / 2.6 | 84 | 2.52 | 8.4 | blocked by a cluster 3–4 m ahead, episode start (alternative clip) |
| 9 | crowd_v1 | 075p_mixed_0 | 0.3–1.8 | 5 / 4.1 | 55 | 0.58 | 7.5 | too short contact-free |
| 10 | kept_v2 | snapshots_v2_22 | 0.8–3.3 | 3 / 2.3 | 36 | 0.57 | 7.5 | dropped (mild) |

Clips in `ops/jazz/blocked_clips_base_bc/clips/` (all 720x540; the closest distance shown is over the whole clip):
| clip | stage | clip t s | length | speed-up | size | closest in clip |
|---|---|---|---|---|---|---|
| blocked1_crowd_v1_050p_cross_0_t14.mp4 | crowd_v1 050p_cross_0 | 13.6–23.7 | 10.2 s | x1.8 | 0.59 MB | 0.575 m |
| blocked2_snapshots_v2_09_t2.mp4 | snapshots_v2_09 | 0.7–15.7 | 15.1 s | x1.6 | 1.03 MB | 0.646 m |
| blocked3_crowd_v1_050p_mixed_0_t11.mp4 | crowd_v1 050p_mixed_0 | 9.3–17.5 | 8.3 s | x1.8 | 0.53 MB | 0.66 m |
| blocked4_dgap_fail_v2_03_t1.mp4 | dgap_fail_v2_03 | 0.3–9.3 | 9.0 s | x1.7 | 0.59 MB | 0.949 m |
| blocked5_dgap_fail_v2_01_t9.mp4 | dgap_fail_v2_01 | 7.1–17.6 | 10.6 s | x1.7 | 0.66 MB | 0.596 m |

- Best for "route really blocked": **blocked1** (a crossing stream of up to 7 peds on the line; the robot swings 100° off it and threads through with no contact). Next is **blocked2** (11 s of bending around groups on the line, then a contact-free goal).
- Files in `ops/jazz/blocked_clips_base_bc/`:
  - `moments.csv`: the requested columns, plus rank, score, the frame-check verdict and the clip name.
  - `all_runs.csv`: all 55 blocked runs, with the criteria each one fails.
  - `frames/`: the top-10 mid frames.
  - The scripts `blocked.py` and `make_clips.py`.
  - The per-sample timeline is only in the container: `/root/il_data/base_bc_explore/t023_blocked/blocked_timeline.csv`.

## Problems / needs
- Only the jazz T022 sessions were used. The silverbolt T014/T018 sessions are not on this PC.
- The data is thin. Only 17 moments pass, and most crowd_v1 blockages fail because base_bc either touches a ped or slows below 0.25 m/s within 3 s of the blockage.
  - blocked5 (dgap_fail_v2_01) only reaches blocked = 2. It is the weakest of the five.
  - If the user wants a stronger 5th clip, #8 (075p cluster at the episode start, x3.5 speed-up) is the alternative.
- blocked2 is 15.1 s, 0.1 s over the limit because of frame rounding.
- I read "pale-yellow line = goal direction" from the RViz view and did not verify it in the RViz config.
- Nothing is running, and nothing was changed in the code repos.
