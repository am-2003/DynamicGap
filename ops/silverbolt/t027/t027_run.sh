#!/bin/bash
# T027 (silverbolt): one recorded run of ewan_daniel_v2v6_nodyn_rec (= t025_run.sh with the v2..v6 suite). usage: t025_run.sh <data_root>
R=$1; MODEL=/root/il_data/models/aditya_ewan_r0_retrain_seed2/gap_scorer.json
mkdir -p "$R/video" "$R/logs"; source /root/.bashrc_il; export DISPLAY=:1
LOG=$R/logs/launch.log
python3 /root/il_data/tools/t025_supervise.py "$R" "$LOG" "$MODEL" &
bash /root/arena_ws/src/planners/dynamic_gap/il_tools/snapshot_envs/scripts/video_kept_v2/record_view.sh "$R/video" second > "$R/logs/record_view.log" 2>&1 &
sleep 1
roslaunch arena_bringup start_trials.launch tm_modules:=benchmark benchmark_suite:=ewan_daniel_v2v6_nodyn_rec.yaml ped_vmax:=0.25 record_il:=true il_data_root:=$R il_operator:=dynamicgap_auto > "$LOG" 2>&1
wait
