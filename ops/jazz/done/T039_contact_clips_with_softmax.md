# T039: re-render the T038 contact clips with candidate trajectories + softmax %, environment and machine
Status: partially-done
When: 2026-12-23 13:04–14:25 EST on jazz

**Summary:** No clip could show the candidate trajectories or softmax %. None of the 30 contact episodes' session bags recorded the candidate stream, on jazz or on sunstreaker.

All 30 clips were re-rendered with the task's fallback instead:
- No candidates or softmax %; each clip says so on screen.
- DynamicGap's executed trajectory drawn thick, plus the global plan.
- The full new overlay: machine, run, environment, episode, sim time, min ped distance, robot speed.

## Done
1. **Checked what the bags record.** I checked both the jazz session (`dgap_26-12-22_20-36-14_ewan_50ped_daniel_v2`) and the sunstreaker sessions (Dec 3 build).
   - Topics present: `/map`, pedsim agents, `/rto/odom`, `/rto/scan`, `/rto/cmd_vel`, `/rto/acc`, `/rto/curr_exec_dg_traj`, `/rto/move_base_flex/NavfnROS/plan`, goal, `/scenario_reset*`, `/tf`.
   - Missing: **no `/rto/manual_gap_sample`** (the il_bags candidate stream) and **no `/rto/manual_gap_scan_gaps`** (schema 5).
   - Consequence: the per-tick candidates don't exist in these bags, so they can't be scored with `aditya_ewan_r0_retrain_seed2/gap_scorer.json`.
   - Why it can't be worked around: `il_dataset.candidate_features()` needs the recorded candidate fields (DynamicGap's terminal/clearance costs, path, timing, tube). They can't be rebuilt offline without re-running the planner on the scans, which would mean starting nodes (and on jazz's build, not the Dec 3 one). So I did not do it.
2. **Looked for Anthony's softmax-% visual.**
   - `git grep` across all `origin/*` branches of the DynamicGap repo (C++/Python) and the share: the only softmax is `il_tools/il_model.py`, i.e. our own model's training softmax over a tick's feasible candidates.
   - The closest RViz text is in `origin/dean_original_density_gru` `src/Planner.cpp` (~l.4440–4560). It labels each candidate's end with `cost=` and `base=` (no density), not a percentage.
   - **Anthony's formula was not found**, so nothing to match. If Aditya can point to the branch or folder, it can be matched once candidates are recorded.
3. **Wrote `render_contact_clip_v2.py`**, built from T038's renderer. Same window, encoding (720×540, 20 fps, x264 crf 26) and drawing as T038, plus:
   - **Thick green = DynamicGap's executed trajectory**: `/rto/curr_exec_dg_traj`, ns `currentTraj`, the latest tick ≤ the frame time.
     - It is given in `rto/base_link`; I placed it in the world with the odom pose at publish time, starting from the robot's position (the marker's first point is the next waypoint, 0.2–0.5 m ahead).
     - I checked the transform against actual motion: the angle between the planned direction and the robot's next 0.5 s of odom is a median 3.1° / 3.9°, p90 18–21° (about 2,300 ticks each, jazz and sunstreaker).
   - **Dotted = global plan** (NavfnROS).
   - **Overlay:**
     - Line 1: machine | run | ep | result.
     - Line 2: `env: 50ped_daniel vN = 0_50ped_middle_start_vN`.
     - Line 3: t, sim time, min ped distance, robot speed.
     - The CONTACT flash is on line 3, so long titles aren't covered.
   - **Legend in every clip:** "thick green = DynamicGap's executed trajectory … candidate trajectories + base BC softmax %: NOT RECORDED in this bag (no /rto/manual_gap_sample)".
   - Change from T038: the robot's 3 s trail no longer crosses the episode reset. In T038 it could show a straight line from the previous episode's end.
   - If a future session does have `/rto/manual_gap_sample`, the script stops with a message rather than silently skipping candidates. That code path (drawing candidates, scoring with il_model, softmax) is not written yet.
4. **Rendered all 30 contact clips**, running in `il_aditya` with `docker exec -d` (no sim running, none started).
   - Two earlier runs I stopped myself (CONTACT badge overlapped the title; a stray duplicate start) were moved to `~/aditya_il_share/ewan_analysis_t039/_discarded/`. Nothing was deleted.
5. **Saved and uploaded.**
   - Saved to `ops/jazz/ewan_analysis/clips_v2/`: 30 mp4 + `contact_sheet_v2.jpg` + a copy of the script. The script is also at `ops/jazz/ewan_analysis/render_contact_clip_v2.py`. T038's `clips/` is untouched.
   - Uploaded with `rclone copy` to `gtonedrive:ewan_replicate_1222/analysis/clips_v2/`. `rclone check --size-only`: 32/32 match, 0 differences.

## Results
- **Clips:** 30, 161–666 KB each, all under 1.5 MB; 9.3 MB in total. Working copy: `~/aditya_il_share/ewan_analysis_t039/clips_v2/` (with stills).
- **Per clip, candidates and softmax are omitted** because the bag has no `/rto/manual_gap_sample`:
  - jazz_ff0 (jazz, ff 0 real 0), v6 ep00–ep04: omitted, not recorded.
  - sun_ff03 (sunstreaker, ff 0 → 0.3), v3 ep01, v4 ep00, v5 ep02, v6 ep01, v7 ep02, v7 ep03, v8 ep04, v11 ep00–ep04: omitted, not recorded.
  - sun_ff0 (sunstreaker, ff 0 patched), v3 ep03, ep04; v6 ep00, ep02, ep03, ep04; v7 ep03, ep04; v9 ep04; v11 ep01–ep04: omitted, not recorded.
  - All 30 do show DynamicGap's executed trajectory and the global plan.
- **Model vs DynamicGap pick:** not computable for the same reason.

## Problems / needs
- **To get the visual Aditya wants:** re-run the contact scenarios with the IL recorder on, so the bags carry `/rto/manual_gap_sample` and `/rto/manual_gap_scan_gaps`. That means an il_gap_selection session with the sample publisher, as the IL collection sessions do, using DynamicGap autopilot. Then extend `render_contact_clip_v2.py` to:
  - draw every feasible candidate (thin) and DynamicGap's pick (thick);
  - score the candidates with `il_dataset.candidate_features` + `gap_scorer.json`;
  - label each as `NN% (score)`, with softmax over the tick's feasible candidates as in `il_model.py`.

  That needs a sim run, so it is a new task decision for Aditya.
- **Anthony's softmax-% code was not found** on any `ivaROS/DynamicGap` branch or in the share. Please give the branch or folder if it should be matched.
- **Repo branch differs from the rules.** The container's `dynamic_gap` checkout is on branch `mgs_bc`, not `dagger` as the rules file says. I did not change it.
- **Harmless warning:** every bag prints `Characters replaced when decoding message pedsim_msgs/PedsimAgentsDataframe … byte 0xff` (same as T038).
