#!/bin/bash
# inside il_aditya (started by model_eval.sh): a learned gap scorer DRIVES the final suite, recorded like the DynamicGap runs:
# Xvfb :95 + record_view (screen video, softmax labels, plan), labels keeper, IL bags. $1 = PC, $2 = name, $3 = gap_scorer.json
PC=$1; NAME=$2; MODEL=$3; R=/root/il_data/final9eval_${NAME}_${PC}_rec; LOG=${R}_launch.log
mkdir -p $R/video; source /root/.bashrc_il; echo "$MODEL" > $R/model_path.txt; md5sum $MODEL >> $R/model_path.txt
pgrep -f "Xvfb :95" >/dev/null || { Xvfb :95 -screen 0 1400x1050x24 > $R/xvfb95.log 2>&1 & sleep 2; }
for s in /root/arena_ws/src/planners/dynamic_gap/il_tools/snapshot_envs/scripts/video_kept_v2/record_view.sh /root/il_data/t049_rec/video/record_view.sh /root/il_data/t040_hard_silverbolt_rec/video/record_view.sh; do [ -f $s ] && { cp $s $R/video/; break; }; done
bash $R/video/record_view.sh $R/video second > $R/video/record_view.log 2>&1 &
bash /root/share/final10/final10_labels_keeper.sh $R > $R/labels_keeper.out 2>&1 &
sleep 1; export DISPLAY=:1
roslaunch arena_bringup start_trials_t041_model.launch benchmark_launch_file:=start_trials_t041_model.launch tm_modules:=benchmark benchmark_suite:=final9eval_${PC}.yaml ped_vmax:=0.25 learned_gap_scorer:=true learned_gap_scorer_path:=$MODEL record_il:=true il_data_root:=$R il_operator:=model_$NAME > $LOG 2>&1
wait
