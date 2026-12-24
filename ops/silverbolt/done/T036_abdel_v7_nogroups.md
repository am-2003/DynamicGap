# T036: Dean's v7 without group code, DynamicGap, 10 episodes
Status: done. All 10 episodes ran: **9 GOAL and 1 TIMEOUT**. Everything is scored, clipped and uploaded.
- **Every episode has a contact at about 10 s.** That is the moment the eastbound wall (0.72 m/s) and the westbound clusters meet on the robot's start line.
- **The robot went through the bottom gap 7 times and the north gap 3 times.**

When: 2026-12-24 16:57–17:14 EST on silverbolt. The run itself was 16:58:42–17:09:53. T035 had already finished.

## Done
1. **Nothing was running:** the campaign is idle, and there is no roslaunch, rosmaster, Xvfb, rviz or ffmpeg in `il_aditya`. Only the old stray `move_base_legacy_relay.py` (pid 1663454) is there.
2. **Scenario installed** with `cp -n` next to v7 as `simulation-setup/worlds/gru_learn/scenarios/dean_clusters_6x4_tight_sp0.65_v7_nogroups.json`.
   - md5 is `a0b0a7125a3936cc164c6700b226d4e1`, as the task says. v7 (`8b4aa067…`) is untouched.
3. **Setup is the same as T032; nothing was rebuilt.**
   - Global costmap `1a4b11d6…`, `ped_agent.cpp` `24803225…`, model `ba43bd2e…`, `VMAX = lp("VMAX", 0.25)`, `projection_operator: false`.
   - dynamic_gap is on `shadow_labels_local` at 79e2f2c, clean.
   - Launch is `start_trials_t041_shadow.launch` (`dc023a0e…`).
4. **Suite** `abdel_v7_nogroups_rec.yaml` (md5 `7164ff49…`, written with noclobber): 1 stage, gru_learn, 10 episodes, timeout 120 s.
   - The run, watchdog and labels_keeper scripts are T035's with only the paths changed (diffs checked). Xvfb :95 + `record_view.sh second`.
   - Data root `/root/il_data/abdel_v7_nogroups_rec`. Scripts are in `t036/`.
5. **First-3-min checks: all passed.**
   - Live params: `/force_factor` 0.0, `/ped_vmax` 0.25, shadow true, `learned_gap_scorer` false, `man_gap` false, global `obstacle_layer` false, `static_map` true, `semantic_layer/observation_sources` '', local `obstacle_layer` true, `projection_operator` false.
   - `costmap_ped_check.py`, 3 samples: 0/10 + 0/31 peds on lethal global-costmap cells.
   - `/rto/manual_gap_sample` and `/rto/model_score_labels` are both at 10.0 Hz.
   - Recording still `t036/recording_check.jpg` shows the labels and the purple plan. My first try came out black (frame taken at the end of the growing file); it is in `t036/_discarded/`.
6. **Run:** 10/10 episodes; the watchdog logged "run ended normally". RTF was 0.75–0.78. The only "has died" line is the normal rosmaster SIGTERM at the benchmark relaunch.
7. **Scoring and clips.**
   - Scored with `score_t038.py` (unchanged), run `silverbolt_abdel_v7_nogroups`.
   - The ped check and crossing side come from `t036/t036_analysis.py`, which reads the session bag.
   - Clips and the full video come from `t036/make_clips_t036.py`. That is `make_clips_t032.py` with only the banner (env + json name) and the file names changed. Frame check: `t036/clip_frame_check.jpg`.
8. **Upload** with `rclone copy` to `gtonedrive:abdel_v7_cluster/silverbolt_nogroups/`. `check --size-only --one-way`: **34 matching, 0 differences** (212 MB). Uploaded:
   - CSVs and the summary
   - 10 clips and the full labelled video
   - `raw/`: screen.mkv, episodes.csv, launch log, ped CSV
   - the suite, the scenario and the scripts

## Results
**Ped check, episode 0, from `/pedsim_simulator/pedsim_agents_data` in the session bag** (`abdel_v7_nogroups/t036_ped_speeds_ep0.csv`, `t036_formation_ep0.csv`):
- **Wall agents 25–40:** the message vmax is 0.8. Median speed from 3 to 30 s is **0.65 m/s** (per-agent 0.56–0.72); the max is **0.720** (0.9 × 0.8, as expected). Agents below 0.72 are the ones slowed while passing through the clusters.
- **Other agents:** the message vmax is 0.25. Median speed is 0.21 (0.20–0.225), and the max is **0.225**, so all are ≤ 0.25. ✔
- **Formation:** the clusters stay as parallel blocks. The lateral spread (max y − min y of the 4 members) starts at 1.95 m:

  | cluster | t = 5 s | t = 10 s | t = 15 s | max offset drift, m |
  |---|---|---|---|---|
  | C1–C6 | 2.21–2.37 | 2.13–2.24 | 2.18–2.31 | ≤ 0.27 at 5 s, ≤ 0.19 at 10–15 s |
  | wall_1–4 | 1.95–2.12 | 1.82–2.13 | 1.93–2.10 | ≤ 0.11 |

  - Max offset drift is the largest change in a member's y offset from the cluster mean, compared with spawn.
  - The westbound clusters open out by about 0.2–0.4 m within 5 s (social force), then hold.
  - Wall clusters keep their width. They stretch along x (x spread 0.2–0.7 m at 10–15 s) while passing through the clusters.

**Per episode.** Contact = centre ≤ 0.55 m. Side is the robot's y where it first crosses x = 14.4; north if y > 12.

| ep | result | time s | contacts | first contact: t, ped, min m, robot m/s | closest: ped, min m, robot m/s | side (y at x = 14.4) |
|---|---|---|---|---|---|---|
| 0 | TIMEOUT | 121.0 | 21 | 9.7, agent2, 0.03, 0.63 | agent38, 0.02, 0.28 | bottom (10.0) |
| 1 | GOAL | 27.5 | 1 | 9.8, agent35, 0.04, 0.46 | same | bottom (11.6) |
| 2 | GOAL | 21.0 | 1 | 10.0, agent20, 0.15, 0.72 | same | bottom (11.97, just under 12) |
| 3 | GOAL | 25.0 | 1 | 9.8, agent1, 0.02, 0.67 | same | bottom (9.6) |
| 4 | GOAL | 66.0 | 9 | 12.0, agent37, 0.53, 0.75 | agent40, 0.35, 0.59 | north (15.5) |
| 5 | GOAL | 21.5 | 3 | 12.8, agent21, 0.07, 0.42 | same | bottom (11.2) |
| 6 | GOAL | 69.0 | 4 | 9.8, agent7, 0.02, 0.55 | same | bottom (11.3; it waited, crossing only at 63 s) |
| 7 | GOAL | 29.0 | 1 | 9.9, agent36, 0.05, 0.27 | same | north (14.0) |
| 8 | GOAL | 24.5 | 1 | 9.7, agent20, 0.06, 0.59 | same | bottom (11.4) |
| 9 | GOAL | 70.0 | 7 | 10.9, agent39, 0.41, 0.73 | agent40, 0.18, 0.31 | north (15.0) |

- **Totals:** 9/10 GOAL, **10/10 episodes with contact**, 49 contacts. Mean time over goals is 39.3 s. Bottom 7, north 3.
- The full table, with contact durations and the end positions, is in `abdel_v7_nogroups/summary_t036.md`.

**What happens (from the data and the clips):**
- **The first contact always comes at 9.7–12.8 s and lasts 3–22 s.** The robot is still near its start when the eastbound wall (wall_2 at y 9.6–11.55, wall_3 at y 12.2–14.15) and the westbound clusters arrive together.
- With force factor 0, the peds do not avoid the robot. Min distances of 0.02–0.06 m in 7 episodes mean the peds walk through the robot's centre.
- **North-gap runs (4, 7, 9):** the robot passes at y ≈ 14–15.5, inside wall_3/wall_4's band.
  - In ep 4 and ep 9 it was then carried east with wall_4 to x ≈ 30.5 (the wall's end point is x = 29), with repeated contacts with agents 37–40. It came back to the goal at 66 and 70 s.
- **Ep 0** went through the bottom gap but ended up with wall_4 at (30.0, 18.5). It stayed in contact there until the timeout, 12.3 m from the goal.
- **Bottom-gap runs** with no carry-off reach the goal in 21–29 s.

## Problems / needs
- **For Abdel / Dean:** in this layout, contact at about 10 s is unavoidable with force factor 0. The wall reaches the robot's start before the robot can clear it.
  - If Dean's figure assumes the peds react to the robot, that needs force factor > 0 (a task saying so).
  - Otherwise a later wall start (x < 1.5) would separate the two events.
- **Speed nuance:** the wall cruises at 0.72 m/s (0.9 × vmax, from the patched `ped_agent.cpp`), not 0.8.
- **My mistake:** I started the extra ped recorder (`t036_peds_first.csv`, sim 60.7–260.7 s) too late for episode 0, so the episode-0 check uses the session bag instead, which records the same topic at full rate. The CSV is in `raw/` (it covers episodes 1–4).
- **Left in the container** (new untracked files only; nothing existing was changed):
  - the scenario json
  - `arena_bringup/configs/benchmark/suites/abdel_v7_nogroups_rec.yaml`
  - data in `/root/il_data/abdel_v7_nogroups_rec/`
- **Staging copies** a human can move to `_discarded` or remove:
  - `~/t036_upload/` (212 MB, duplicates OneDrive)
  - `~/il_share/t036/out/` (root-owned)
- `Pedsim.VMAX` is still 0.25 and I found no other ped-speed edits. Nothing from this task is still running; I stopped my own Xvfb :95.
