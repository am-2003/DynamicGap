# T004: prepare the "where DynamicGap fails" environment (no simulation; Aditya may be using jazz)

Goal (Aditya): a trainable, testable suite of short episodes cut from the 50-pedestrian TRAINING scenarios
(0_50ped_middle_start_v2/v4/v6/v8 in il_dataset_small_v1; never v3/v5/v7/v9/v10/v11 or smartgap 5/7/10/11,
those are eval), starting a few seconds before moments where plain DynamicGap (no learned scorer) fails.
Pipeline: record plain-DynamicGap episodes -> `il_crowd_moments --sessions ... --make-snapshots` finds
contacts and saves snapshots of their lead-up -> `il_snapshot_suite` bundles them -> test the suite.
Example of the intended snapshots: Aditya's manual ones in /root/share/snapshots (snap_*.json).

Do NOT launch any simulation in this task. Read code and files only, plus the git fetch below.

1. Update the tools in the container (dynamic_gap repo, keep branch dagger; only these files):
   `cd /root/arena_ws/src/planners/dynamic_gap && git fetch -q https://github.com/am-2003/DynamicGap.git snapshot_tool && git checkout FETCH_HEAD -- il_tools/il_crowd_moments il_tools/il_snapshot il_tools/il_snapshot_lib.py il_tools/il_snapshot_suite il_tools/test/test_il_snapshot.py`
   then `python3 il_tools/test/test_il_snapshot.py` (must end OK).
2. Recording plain DynamicGap: find out (from start_trials.launch, record_il.launch and dynamic_gap's
   Planner.cpp / DynamicGapPlanner.cpp) whether `record_il:=true` with `man_gap:=false` (autonomous DynamicGap)
   records a bag with the pedsim topic, odom, tf and `manual_gap_sample` (with `status`, incl. STATUS_COLLIDING).
   If not, what is the minimal way to record those topics for an autonomous run (e.g. an extra rosbag record),
   without changing planner behaviour. Give the exact launch command you would use.
3. The open bug: in suite `il_snapshots_v1` (40 stages, 15 s timeout, scenarios
   `simulation-setup/worlds/gru_learn/scenarios/il_snapshots_v1_NN.json`), Aditya saw that an episode does
   not move on to the next one when the goal is reached. Investigate statically:
   - compare one generated scenario (`il_snapshots_v1_00.json`) with its template
     (`0_50ped_middle_start_v2.json`): keys, types, robot start/goal format, waypoint format;
   - in the task generator / benchmark code, find how an episode ends (goal reached: which goal, radius, which
     topic or check; timeout: which value from the suite stage) and how the next stage is started;
   - list concrete hypotheses for "doesn't advance at goal" (e.g. goal inside an obstacle, goal radius vs the
     moved goal, stage timeout handling for short timeouts, 40 stages on one map) ranked by likelihood, each
     with how to test it in a short run.
4. Report: step-1 result, the recording answer with the command, the bug analysis. Change nothing else.
