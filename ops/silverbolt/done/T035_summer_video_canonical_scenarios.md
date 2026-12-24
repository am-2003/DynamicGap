# T035: 4 canonical 30 s scenarios from the summer DynamicGap video
Status: done. I found all 4 moments in the summer data, built the 4 scenarios and ran each 5 times (20/20 episodes, no mbf death). Everything is uploaded to `gtonedrive:canonical_summer_video/`.
- **Of the 4 behaviours, trapped and dense come back clearly, dead end comes back weakly, and boxed in does not come back** (see the table).
- The main reason is that the summer peds walked about 2.3× faster than ours.

When: 2026-12-24 16:14–16:47 EST on silverbolt. The run was 16:21–16:39 EST.

## Done
1. **Source data:** `rclone copy` of the session to `~/il_share/t035/session/` (70 files, 216 MB).
   - The recorder writes time as secs followed by padded nsecs, so a stored 120.04 means sim 120.4 s.
   - Every `gru_learn_scenario_N` folder keeps being appended to until the end of the session. `gru_learn_scenario_2/rto` holds all 50 episodes.
   - The sim clock never restarts: it runs from 6 s to 1181 s over the whole session.
2. **Source scenario per episode:** each episode resets the peds to the scenario's spawn positions. Matching those against this container's files gives:

   | episodes | source scenario |
   |---|---|
   | 0–5 | `0_50ped_middle_start_v2` |
   | 6–15 | **v4** |
   | 16–20 | v5 |
   | … | … |
   | 46–49 | v11 |

   - v3 never ran.
   - The mean spawn error is 0.02–0.2 m. Start and goal match too.
   - `params.yaml` has `scenario_file: ''`, and data.csv labels every episode `gru_learn_scenario_2`, so the matching is the only way to tell them apart.
   - Sunstreaker's v4 differs from ours in 3 waypoints: agent33, agent47 and agent48 have a first waypoint 0.7–0.9 m off. I took those 3 waypoints from the recorded pedsim destinations; the meta lists them.
   - v4 has **no static obstacles**, and gru_learn is an empty 29×22 m room with only its outer walls.
3. **Time mapping.**
   - The resets at 99.85, 119.84 and 143.865 s are the starts of episodes 4, 5 and 6, so **25:06 = episode 6**.
   - RTF is 0.4266, the mean over 99.85→143.865 s.
   - Mapping: video = 25:06 + (sim − 143.865)/0.4266, and wall = 1780775126.75 + the same offset.
   - The scripts I used to find the moments are `t035/t035_timeline.py` and `t035_find.py`.
4. **Scenarios:** `t035/t035_build.py` uses `il_snapshot_lib.py` from the container, unchanged.
   - Robot start is the interpolated odom pose at t0. Yaw is the direction of motion; the summer odom has no orientation.
   - Goal comes from start_goal.csv: (25.6, 18.0).
   - Peds are placed 1 s back along their velocity (`lead_s` 1), and their remaining waypoints come from v4. `waypoint_mode` 0, type `adult` (pedsim randomises elder/adult itself), no static obstacles.
   - Files are in `t035/scenarios/` with `.meta.json` beside each.
5. **Run:** suite `t035_canon_summer.yaml` (md5 `68e95732…`): 4 stages × 5 episodes, map gru_learn, timeout 30.
   - Same launch as T032: `start_trials_t041_shadow.launch` (`dc023a0e…`), Xvfb :95 + `record_view.sh second`, labels keeper and watchdog. The scripts are T032's with only the paths changed.
   - Checks before and during the run all passed:
     - global costmap `1a4b11d6…`, `ped_agent.cpp` `24803225…`, model `ba43bd2e…`, VMAX 0.25, `projection_operator` false
     - live params: `/force_factor` 0.0, shadow true, global `obstacle_layer` false, `static_map` true
     - costmap check: 0/50 peds on lethal global cells, 3 samples
     - `/rto/model_score_labels` at 10.0 Hz
     - recording still `t035/recording_check_150s.jpg` shows the labels and the purple plan
   - RTF was about 0.60. The watchdog logged "run ended normally". The only "has died" lines in the launch log are the normal shutdowns.
6. **Scoring, stills, clips and video.**
   - Scoring is `t035_score.py` + `t035_metrics.py`; the same metrics on the summer data are in `t035/summer_reference.txt`.
   - Stills, clips and the full video come from `t035_clips.py`. Each clip covers the episode's 30 s of sim time, played back at sim speed so it lasts 30 s.
   - The yellow line in every frame reads "global planner: static map only (the summer run had dynamic agents in the global planner)".
7. **Upload:** `rclone copy` to `gtonedrive:canonical_summer_video/{scenarios,stills,clips,video,results,scripts}`. `check --size-only` gives 0 differences: 41 objects, 166 MiB.

## Results
**Where each moment is in the summer run** (t0 = start of the scenario):

| scenario | episode / folder | t0 sim (video) | behaviour window, sim (video) | what the data shows |
|---|---|---|---|---|
| `canon_summer_2500_trapped` | 6 / `gru_learn_scenario_3` | 144.365 (25:07) = reset + 0.5 s | 144.4–159.0 (25:07–25:41) | Starts with 4 peds within 3 m. Over 15 s it drives 12 m of path but gets only 3.9 m closer to the goal. It has ≥ 3 peds within 1.5 m from 8 s on. |
| `canon_summer_2658_dense` | 7 / `gru_learn_scenario_3` | 191.8 (26:58) | 196.8–201.0 (27:10–27:20) | Densest moment in episodes 6–9: 10–12 peds within 3 m and 2–4 within 1.5 m, with the robot at 0.4–0.6 m/s. |
| `canon_summer_2858_boxed_in` | 9 / `gru_learn_scenario_3` | 241.8 (28:56) | 246.8–249.8 (29:07–29:14) | Peds close in from the front (2–3) and from behind (1–3) at the same time. The robot stops at 248.0–249.4 s with 5 peds within 1.5 m, then backs out. |
| `canon_summer_3533_dead_end` | 15 / `gru_learn_scenario_5` | 408.8 (35:27) | 413.4–416.8 (35:38–35:46) | **There is no wall or obstacle dead end:** the robot is never closer than 5 m to a wall. It drives NE into a pocket with 3 closing peds ahead, reverses twice (414.8 s, 416.0 s; 5 within 1.5 m), then gets out. |

- For the dead end, an alternative is episode 14 at 390–396 s (35:00–35:15): the robot heads SE away from the goal into 12 peds and turns back. I chose episode 15 because its timing fits 35:33 better.
- The anchor reset is 143.865 s; the first recorded sample after it is at 144.0 s.

**Reproduction:** 5 episodes each, timeout 30 s.
- Time is 30 s for every episode except one GOAL at 28.5 s.
- Min ped distance is the minimum over the 5 episodes, with the range in brackets.
- "≥3 peds within 1.5 m" and "net progress" list one value per episode.
- The summer column gives the same metrics over 30 s from t0 in the summer data.

| scenario | result | min ped distance, m | ≥3 peds within 1.5 m, s | net progress toward goal, m | behaviour back | summer (same metrics) |
|---|---|---|---|---|---|---|
| trapped | 0 GOAL / 5 TIMEOUT | 0.61 (0.61–0.89) | 2.3, 7.2, 1.6, 3.1, 0.4 | 11.1, 1.9, 4.4, 12.2, 11.1 | **trapped 3/5** (< 5 m progress in 15 s and ≥ 2 s with ≥ 3 peds within 1.5 m) | 0.52 m, 15.4 s, 8.7 m, 3.9 m in 15 s |
| dense | 1 GOAL (28.5 s) / 4 TIMEOUT | 0.58 (0.58–0.83) | 1.9, 12.9, 14.4, 1.5, 8.1 | 8.2, 4.8, 3.5, 9.1, 5.5 | **dense 3/5** (≥ 10 peds within 3 m; max 9/11/13/9/12) | 0.53 m, 7.8 s, 9.1 m, max 12 |
| boxed in | 0 / 5 TIMEOUT | 0.73 (0.73–0.94) | 0.9, 0.7, 3.0, 5.9, 3.4 | 4.4, 11.7, 10.5, 5.4, 12.0 | **boxed in 0/5** (stop ≥ 0.8 s with ≥ 3 peds within 1.5 m closing from opposite sides; best was 0.7 s in ep 3) | 0.48 m, 4.6 s, 13.7 m, 1.0 s stop |
| dead end | 0 / 5 TIMEOUT | 0.69 (0.69–0.89) | 1.3, 0.0, 4.8, 4.1, 0.3 | 0.7, 12.8, 4.1, 11.5, 1.6 | **dead end 4/5** by the reversal rule. The rule is weak: it also fires in 13 of the other 15 episodes. More specific: in ep 0 and ep 4 the robot ended 3.2 / 3.9 m *farther* from the goal after 15 s. | 0.50 m, 3.0 s, 13.4 m, 2 reversals |

- **No contacts in any of the 20 episodes**, while the summer windows each had 1–2 (≤ 0.55 m). All 4 summer moments also count as "dense" (max 11–12 within 3 m), so the scenarios do keep the crowd.
- **The peds are about 2.3× slower than in the summer.** Summer peds walked at a median 0.51 m/s (max 0.64); here VMAX 0.25 gives a cruise of about 0.225 m/s. That likely explains why the fast closing-in that produced "boxed in" doesn't reappear, and why there are no contacts.
- **Global planner differs from the summer run.** The summer run had dynamic agents in the global planner; this run uses the static map only (as T032).
- The flags are my heuristics; the definitions are in `t035/t035_metrics.py`.
- `Pedsim.VMAX` is still 0.25. No other ped-speed edits were found.

**Files:**
- `ops/silverbolt/t035/`:
  - `scenarios/` (4 json + meta)
  - `stills/`: t = 2 s and t = 15 s for each scenario
  - `clips/`: one 30 s clip per scenario, plus `clips.csv`
  - `results/`: episodes csv, suite, score log
  - `summer_reference.txt`
  - the scripts
- Full labelled video: `gtonedrive:canonical_summer_video/video/t035_silverbolt_canon_summer_full_labelled.mp4` (139 MB). Also in the container at `/root/il_data/t035_canon_summer/full/`.
- Scenario md5s: trapped `8e82cf08…`, dense `340ad209…`, boxed in `9fa4078b…`, dead end `b8416a8f…`.

## Problems / needs
- Nothing blocking.
- **Decision for Abdel / Aditya:** to get closer to the video, rerun with VMAX ≈ 0.57 (cruise ≈ 0.51 m/s, the summer speed) and/or dynamic agents in the global planner. That needs a task saying so.
- **The video timings are estimates** from one RTF; the error is about ±5 s of sim at 35:33. The dead-end choice (episode 15 rather than 14) depends on it.
- **Left in the container** (new untracked files only; nothing existing was changed):
  - the 4 scenario jsons, plus their 4 `.meta.json` copied by mistake, in `simulation-setup/worlds/gru_learn/scenarios/`. The metas are harmless and can be moved out.
  - `arena_bringup/configs/benchmark/suites/t035_canon_summer.yaml`
  - data in `/root/il_data/t035_canon_summer/`
- **Staging copies** a human can move to `_discarded` or remove:
  - `~/t035_upload/` (133 MB, duplicates OneDrive)
  - `~/il_share/t035/` (session 216 MB, plus root-owned `out/`)
- **rclone note:** the snap rclone cannot read `~/il_share` ("permission denied"), so uploads go through `~/t035_upload/`.
- Nothing from this task is still running.
