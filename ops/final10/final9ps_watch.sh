#!/bin/bash
# Build the _ps stages and run ONE pass (1 episode per stage) on this PC's desktop to look at before any counted run. Host.
PC=$(hostname -s); case $PC in jazz|mirage) SH=$HOME/aditya_il_share; D=:1;; silverbolt) SH=$HOME/il_share; D=:1;; esac; [ $PC = mirage ] && D=:0
docker exec il_aditya pgrep -f "bin/roslaunch" >/dev/null && { echo "a sim is running: stop it first (bash ops/final10/final9_stop.sh)"; exit 1; }
bash ops/final10/final10_ps_build.sh | tail -11
docker exec il_aditya bash -c "cp /root/share/final10/final9ps_watch.yaml /root/arena_ws/src/arena/arena-rosnav/arena_bringup/configs/benchmark/suites/"
R=/root/il_data/final9ps_watch_${PC}_$(date +%m%d_%H%M); DISPLAY=$D xhost +local:root >/dev/null 2>&1
docker exec -d il_aditya bash -c "source /root/.bashrc_il 2>/dev/null; mkdir -p $R; bash /root/share/final10/final10_labels_keeper.sh $R > $R/labels_keeper.out 2>&1 & export DISPLAY=$D; roslaunch arena_bringup start_trials_t041_shadow.launch benchmark_launch_file:=start_trials_t041_shadow.launch tm_modules:=benchmark benchmark_suite:=final9ps_watch.yaml ped_vmax:=0.25 record_il:=true il_data_root:=$R il_operator:=dynamicgap_auto > ${R}_launch.log 2>&1"
echo "watch run started on $D ($R); 9 episodes, ~15-20 min. Stop: bash ops/final10/final9_stop.sh"
