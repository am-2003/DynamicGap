#!/bin/bash
# mirage, inside il_aditya: DynamicGap on the final9gc suite (1 episode per stage) with RViz on the mirage desktop (:0),
# softmax shadow labels and purple plan as on silverbolt. Recorded (screen not recorded). Started by ops/mirage T001.
R=/root/il_data/final9gc_watch_$(date +%m%d_%H%M); LOG=${R}_launch.log; mkdir -p $R; source /root/.bashrc_il 2>/dev/null
bash /root/share/final10/final10_labels_keeper.sh $R > $R/labels_keeper.out 2>&1 &
export DISPLAY=:0
roslaunch arena_bringup start_trials_t041_shadow.launch benchmark_launch_file:=start_trials_t041_shadow.launch tm_modules:=benchmark benchmark_suite:=final9gc_mirage.yaml ped_vmax:=0.25 record_il:=true il_data_root:=$R il_operator:=dynamicgap_auto > $LOG 2>&1
