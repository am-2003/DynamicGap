#!/bin/bash
# DynamicGap on the 3 reworked stages, 5 episodes each (~25 min), RViz on this PC's desktop, data recorded. Host.
PC=$(hostname -s); D=:1; [ $PC = mirage ] && D=:0
docker exec il_aditya pgrep -f "bin/roslaunch" >/dev/null && { echo "a sim is running: stop it first (bash ops/final10/final9_stop.sh)"; exit 1; }
bash ops/final10/final10_rw_build.sh | tail -5
R=/root/il_data/final9rw_test_${PC}_$(date +%m%d_%H%M); DISPLAY=$D xhost +local:root >/dev/null 2>&1
docker exec -d il_aditya bash -c "source /root/.bashrc_il 2>/dev/null; mkdir -p $R; bash /root/share/final10/final10_labels_keeper.sh $R > $R/labels_keeper.out 2>&1 & export DISPLAY=$D; roslaunch arena_bringup start_trials_t041_shadow.launch benchmark_launch_file:=start_trials_t041_shadow.launch tm_modules:=benchmark benchmark_suite:=final9rw_test.yaml ped_vmax:=0.25 record_il:=true il_data_root:=$R il_operator:=dynamicgap_auto > ${R}_launch.log 2>&1"
echo "started ($R), 15 episodes ~25 min. Score: bash ops/final10/final9rw_score.sh   Stop: bash ops/final10/final9_stop.sh"
