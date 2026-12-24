#!/bin/bash
# T032 (silverbolt): best_case_v5 stages 7-10, same launch as jazz T043/T044: Xvfb :95 + record_view.sh second,
# labels_keeper.sh, roslaunch start_trials_t041_shadow.launch (also as benchmark_launch_file). Run inside il_aditya.
R=/root/il_data/bestcase_nodyn_rec_s7to10; LOG=/root/il_data/bestcase_nodyn_rec_s7to10_launch.log
[ -e $R ] && { echo "$R exists, refusing"; exit 1; }
mkdir -p $R/video; source /root/.bashrc_il
Xvfb :95 -screen 0 1400x1050x24 > $R/xvfb95.log 2>&1 &
sleep 2
cp /root/arena_ws/src/planners/dynamic_gap/il_tools/snapshot_envs/scripts/video_kept_v2/record_view.sh $R/video/
bash $R/video/record_view.sh $R/video second > $R/video/record_view.log 2>&1 &
bash /root/share/t032/labels_keeper.sh > $R/labels_keeper.out 2>&1 &
sleep 1; export DISPLAY=:1
roslaunch arena_bringup start_trials_t041_shadow.launch benchmark_launch_file:=start_trials_t041_shadow.launch tm_modules:=benchmark benchmark_suite:=best_case_v5_s7to10_nodyn_rec.yaml ped_vmax:=0.25 record_il:=true il_data_root:=$R il_operator:=dynamicgap_auto > $LOG 2>&1
wait
