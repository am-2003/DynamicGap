# T005: record plain DynamicGap on the 50-ped training scenarios, build the failure environment, self-test it

Aditya is not using jazz now and has approved simulation runs on it. Follow T004's findings.
Setup must stay: Pedsim.VMAX 0.25, projection_operator false (check both first; stop if not).
Launch every sim DETACHED (`docker exec -d ... > log 2>&1`, never `-it`): a closed terminal kills the
task generator's episode timer (T004). One sim at a time; check nothing is running before each launch.
Stop a run with `docker exec il_aditya pkill -INT -f benchmark_resume:=true`, then wait until
`pgrep -af roslaunch` in the container is empty (if it hangs > 60 s: `docker restart il_aditya`).
X: `DISPLAY=:1 xhost +local:root` once.

0. Update the tools (dagger branch stays):
   `cd /root/arena_ws/src/planners/dynamic_gap && git fetch -q https://github.com/am-2003/DynamicGap.git snapshot_tool && git checkout FETCH_HEAD -- il_tools/il_crowd_moments il_tools/il_snapshot il_tools/il_snapshot_lib.py il_tools/il_snapshot_suite il_tools/test/test_il_snapshot.py && python3 il_tools/test/test_il_snapshot.py` (must be OK).

1. Confirm the timer fix (T004 hypothesis 1): launch `il_snapshots_v1` detached with plain DynamicGap
   (T004's command). Watch `configs/benchmark/logs/dgap_*.log` (or episodes progress) for up to 20 min:
   stages must keep advancing (goal reached or 15 s timeout). Record how many of the 40 completed and how
   (goal vs timeout). Stop it. If it stalls again, report the task generator log/traceback and continue
   with step 2 anyway.

2. Recording suite: create `arena_bringup/configs/benchmark/suites/il_dgap_record_v1.yaml` with exactly the
   four 50-ped stages of il_dataset_small_v1 (il_small_v2_50ped_bottom_right, il_small_v4_50ped_top_right,
   il_small_v6_50ped_bottom_left, il_small_v8_50ped_top_left; same fields, timeout 120), episodes: 5 each,
   and a header comment saying it is for recording plain DynamicGap failures (training scenarios only).

3. Record plain DynamicGap (man_gap:=false, no learned scorer), KEEPING THESE SESSIONS OUT of the BC data
   folder: `il_data_root:=/root/il_data/dgap_auto` (not /root/il_data), `il_operator:=dynamicgap_auto`:
   ```
   docker exec -d il_aditya bash -ic 'mkdir -p /root/il_data/dgap_auto && roslaunch arena_bringup start_trials.launch man_gap:=false tm_modules:=benchmark benchmark_suite:=il_dgap_record_v1.yaml ped_vmax:=0.25 record_il:=true il_data_root:=/root/il_data/dgap_auto il_operator:=dynamicgap_auto > /root/il_data/dgap_auto/launch.log 2>&1'
   ```
   20 episodes, up to 120 s each. Poll every few minutes until the benchmark finishes (all 20 episodes in
   the session's episodes.csv, roslaunch gone) or 60 min pass (then stop it and use what was recorded).

4. Find the failures and build the environment (inside the container, from il_tools/):
   ```
   ./il_crowd_moments --sessions <the new session dir(s) under /root/il_data/dgap_auto/il_gap_selection> --exclude-scenario 'eval|heldout|smartgap' --out /root/share/crowd_moments_dgap --make-snapshots /root/share/snapshots_dgap_fail
   ./il_snapshot_suite /root/share/snapshots_dgap_fail --name il_dgap_fail_v1
   ```
   (defaults are now 0.55 m, 10 Hz, contacts >= 0.05 s, snapshot 3 s before each contact, at most one per
   episode per 8 s). Copy /root/share/crowd_moments_dgap/moments.csv into ops/jazz/ (small).
   If there are fewer than 10 contact snapshots, also add in_crowd events
   (`--snapshot-labels contact,in_crowd` into the same folder, then rebuild the suite with --force) and say so.

5. Self-test: run il_dgap_fail_v1 with plain DynamicGap, recorded the same way into
   `il_data_root:=/root/il_data/dgap_auto_test` (episodes 15 s each), detached; wait until it finishes.
   Then `./il_crowd_moments --sessions <that session> --exclude-scenario '' --out /root/share/crowd_moments_dgap_test`
   (no snapshots). Count per episode whether a contact happened. Copy that moments.csv into ops/jazz/ too.

6. Report: step-1 outcome; recording: episodes, contacts found, contacts per episode, snapshots made;
   the suite (stages, scenario files, goal distances from il_snapshot_suite's output); self-test: share of
   episodes where DynamicGap again makes contact, goal reached vs timeout; anything odd. Do not launch the
   suite for driving; that is the next task.
