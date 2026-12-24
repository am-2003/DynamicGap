#!/bin/bash
# T037 rest (after the mbf crash in episode 35; data root and suite only). (silverbolt): t036_run.sh with the data root, suite and labels_keeper path changed. T036: t035_run.sh (= t032_run.sh) with the data root, suite and labels_keeper path changed. Xvfb :95 + record_view.sh second,
# labels_keeper, roslaunch start_trials_t041_shadow.launch (also as benchmark_launch_file). Run inside il_aditya.
R=/root/il_data/t037_merged_silverbolt_rec_rest; LOG=/root/il_data/t037_merged_silverbolt_rec_rest_launch.log
[ -e $R ] && { echo "$R exists, refusing"; exit 1; }
mkdir -p $R/video; source /root/.bashrc_il
Xvfb :95 -screen 0 1400x1050x24 > $R/xvfb95.log 2>&1 &
sleep 2
cp /root/arena_ws/src/planners/dynamic_gap/il_tools/snapshot_envs/scripts/video_kept_v2/record_view.sh $R/video/
bash $R/video/record_view.sh $R/video second > $R/video/record_view.log 2>&1 &
bash /root/share/t037/t037_labels_keeper_rest.sh > $R/labels_keeper.out 2>&1 &
sleep 1; export DISPLAY=:1
roslaunch arena_bringup start_trials_t041_shadow.launch benchmark_launch_file:=start_trials_t041_shadow.launch tm_modules:=benchmark benchmark_suite:=amended_v6v11_canon_1224_part_silverbolt_rest.yaml ped_vmax:=0.25 record_il:=true il_data_root:=$R il_operator:=dynamicgap_auto > $LOG 2>&1
wait
