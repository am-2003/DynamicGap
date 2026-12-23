# T040: re-run DynamicGap on Ewan's v6 and v11 WITH screen recording, labelled clips of every contact
Status: done (on the 3rd attempt; attempts 1–2 were stopped/invalid and moved to `_discarded`, see Problems)
When: 2026-12-23 15:13–17:26 EST on jazz

## Done
1. **Pre-checks.** Nothing was running: T039 had finished, the campaign was idle, and there was no roslaunch, rosmaster or il_eval.
   - `xhost +local:root` on :1 OK.
   - `constants.py:214 VMAX = lp("VMAX", 0.25)`.
   - `dgap_local_planner_params.yaml: projection_operator: false`.
   - dynamic_gap on `mgs_bc` @ 4734b48.
   - The pedsim T029 patch is in place (`ped_agent.cpp` md5 `248032250af5…`).
2. **Suite** `arena_bringup/configs/benchmark/suites/ewan_daniel_v6v11_rec.yaml`.
   - Written with noclobber; no file existed before. md5 `b45d5dab5110b3f8b0b03815e3fa62b9`. Copy at `ops/jazz/t040/`.
   - Two stages, `ewan_50ped_daniel_v6` and `ewan_50ped_daniel_v11` (gru_learn, `0_50ped_middle_start_v6/v11.json`), 10 episodes each, timeout 180 s. Same as T035 otherwise.
3. **Launch and recording.**
   - Xvfb :95 was already running, so I used it.
   - `record_view.sh /root/il_data/ewan_v6v11_rec/video second` was started first, then the T035 command with `benchmark_suite:=ewan_daniel_v6v11_rec.yaml ped_vmax:=0.25 record_il:=true il_data_root:=/root/il_data/ewan_v6v11_rec il_operator:=dynamicgap_auto`.
   - **Attempt 1 (15:14): the recording check failed.** The still showed a frozen RViz with no robot or peds. Three stale `rviz_recording` processes from Dec 21 (pids 1887281/1898113/1909525, already listed in T035) were stacked on top of the new window on :95.
     - Per the task I **stopped the run** after 2 episodes.
     - I killed those 3 stale RViz processes.
     - I moved the data to `/root/il_data/_discarded/t040_attempt1_stale_rviz_on_95/`.
   - **Attempt 2 (15:17): the recording check passed, but the run was invalid.** See Problems: move_base_flex segfaulted 1.9 s into v6 ep2. I found this only at scoring time, after the run ended (16:53).
     - Moved to `/root/il_data/_discarded/t040_attempt2_mbf_segfault_v6ep2/`.
     - Evidence is in `ops/jazz/ewan_v6v11_rec/attempt2_mbf_crash/`.
   - **Attempt 3 (17:01–17:18 EST): clean.** Checks at +2 min:
     - `screen.mkv` exists and grows (28.8 → 30.4 MB in 5 s).
     - `video_start_wall.txt` is written.
     - The still shows RViz with the robot, peds and DynamicGap trajectories (mean luma 193, not black): **`ops/jazz/t040/recording_check.jpg`**.
     - mbf is alive, `/force_factor` 0.0, 50/50 `robot_ffactor 0.0`, 50/50 `vmax 0.25`.
     - I ran a watchdog that would have stopped the run if move_base_flex died. It did not fire; the run ended normally and `video_done` was written.
4. **Scoring** with `ops/jazz/ewan_analysis/score_t038.py`, unchanged (ped centre ≤ 0.55 m, run name `jazz_ff0_rec`). Took 4 min.
5. **Clips and full video:** `ops/jazz/ewan_v6v11_rec/make_clips_t040.py`, run in the container.
   - Sim→video time is linear per episode between its reset and the next begin (wall, sim) from `episodes.csv`, relative to `video_start_wall.txt`. This is the make_video.py approach, with each episode's own RTF (0.56–0.60).
   - Window: first contact −6 s … +6 s, the end extended to cover the whole first contact +1 s, cap 15 s. All contacts fit, so every clip is 12.0 s.
   - Encoding: H.264 veryfast, crf 26, 1280 wide.
   - Overlay:
     - Line 1 is the requested label, e.g. `jazz | DynamicGap | pedsim ff 0 | 50ped_daniel v11 (0_50ped_middle_start_v11) | episode 8 | CONTACT at t=25.0 s`.
     - Line 2: result, number of contacts, ped id, min distance, robot speed.
     - A red `CONTACT (<=0.55 m)` badge shows while each contact is on.
   - Checked frames at the contact moment: a ped overlaps the robot.
   - My first render cut off the end of line 1 at 1280 px. It is moved to `/root/il_data/ewan_v6v11_rec/_discarded/render1_title_cut_off/`; the fonts are now smaller.
6. **Upload:** `rclone copy` to `gtonedrive:ewan_replicate_1222/rerun_v6v11_recorded/`. `rclone check --size-only`: 20/20 match, 0 differences.
   - Contents: clips + clips.csv, the full labelled mp4, episodes/contacts CSVs, the suite, the script, recording_check.jpg, and `raw/` (screen.mkv, video_start_wall.txt, episodes.csv).
   - Staged at `~/aditya_il_share/ewan_v6v11_rec_t040/`.

## Results
| stage | episodes | goals | contact episodes | contacts | mean time s | closest ped m |
|---|---|---|---|---|---|---|
| v6 (0_50ped_middle_start_v6) | 10 | 10 | **6** (ep 0,1,2,5,6,9) | 7 | 32.2 | 0.410 |
| v11 (0_50ped_middle_start_v11) | 10 | 10 | **4** (ep 2,3,4,8) | 4 | 22.6 | 0.401 |

- No timeouts. Compared with T035 (5 episodes each): v6 5/5 contact episodes, v11 0/5. All contacts are grazes (min 0.40–0.55 m), robot 0.15–0.75 m/s at contact.
- Clips in `ops/jazz/ewan_v6v11_rec/clips/` (0.89–1.28 MB, all 12 s, episode numbers 0-based within the stage):

| clip | first contact t (s) | min m | contact length s |
|---|---|---|---|
| t040_jazz_dgap_ff0_v6_ep00_contact_t28.9.mp4 | 28.9 | 0.422 | 1.41 |
| t040_jazz_dgap_ff0_v6_ep01_contact_t29.1.mp4 | 29.1 | 0.410 | 0.57 |
| t040_jazz_dgap_ff0_v6_ep02_contact_t19.1.mp4 | 19.1 | 0.545 | 0.16 |
| t040_jazz_dgap_ff0_v6_ep05_contact_t32.2.mp4 | 32.3 | 0.510 | 0.36 |
| t040_jazz_dgap_ff0_v6_ep06_contact_t18.9.mp4 | 18.9 | 0.544 | 0.13 |
| t040_jazz_dgap_ff0_v6_ep09_contact_t9.9.mp4 | 9.9 (2nd at 20.4) | 0.549 / 0.444 | 0.02 / 0.61 |
| t040_jazz_dgap_ff0_v11_ep02_contact_t17.6.mp4 | 17.6 | 0.527 | 0.21 |
| t040_jazz_dgap_ff0_v11_ep03_contact_t26.5.mp4 | 26.5 | 0.454 | 1.24 |
| t040_jazz_dgap_ff0_v11_ep04_contact_t18.2.mp4 | 18.2 | 0.537 | 0.25 |
| t040_jazz_dgap_ff0_v11_ep08_contact_t25.0.mp4 | 25.0 | 0.401 | 2.19 |

- Clips play in wall time, so the sim runs at about 0.58× real speed in them.
- Full video: `t040_jazz_dgap_ff0_v6v11_full_labelled.mp4`, 98.8 MB, 16:05. It has a per-episode label and red contact badges. It is on OneDrive only (too big for git).
- Data: `/root/il_data/ewan_v6v11_rec/`
  - session `il_gap_selection/dgap_26-12-23_16-01-28_ewan_50ped_daniel_v6/` (holds both stages)
  - `video/screen.mkv` (260 MB)
  - `scored/`, `clips/`, `full/`
- CSVs are also in `ops/jazz/ewan_v6v11_rec/`.

## Problems / needs
- **Attempt 2 was invalid because of the known jazz mbf segfault.**
  - `[rto/move_base_flex-5] process has died [... exit code -11 ...]`. The last `/rto/cmd_vel` in the bag is at sim 78.68 s, 1.9 s into v6 ep2: (−0.71, −0.24).
  - That command stayed applied, so in all 18 later episodes (v6 ep2–9 and all of v11) the robot drove straight into the west wall (x≈0.83) and sat there until the 180 s timeout.
  - Scored as is, attempt 2 would show 18 identical TIMEOUTs with fake "contacts" (peds walking past the parked robot).
  - The benchmark does not notice a dead planner. **Any jazz result with a run of identical TIMEOUTs should be checked for this.**
  - I re-ran once, into a fresh folder with a watchdog, rather than report attempt 2. A healthy run takes only ~17 min, and nothing was overwritten. Say so if you'd rather a crash like this stop the task instead.
- The recording check `ffmpeg -sseof -1 -i screen.mkv` returns a black frame on a still-growing mkv, which has no duration yet. The frames themselves are fine. I took the check still with a forward seek (`-ss now−8 s`) instead. The black one is kept as `t040/recording_check_sseof_black_growing_mkv.jpg`.
- I killed the 3 stale Dec-21 `rviz_recording` processes on :95. They were frozen leftovers that covered the recording window. Xvfb :95 (started in T034) is left running.
- One `rostopic echo` read during the attempt-3 check showed 1 agent with `vmax: 0.0025`. Three re-reads right after showed 50/50 at 0.25. I took it as a transient and am noting it only.
- Ped speed, the T029 patch and the dynamic_gap branch (`mgs_bc`, not `dagger` as the rules say) are unchanged.
