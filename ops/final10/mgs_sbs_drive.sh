#!/bin/bash
# Drive the 9 final stages yourself (MGS), 2 episodes each (final9_drive.yaml, exactly the earlier drive), in one launch (as the earlier MGS drives); your desktop is screen-recorded
# Host, from ~/ops_dynamicgap, at the PC's desktop (RViz opens on :1). Same launch as the earlier MGS drives; no extra RViz (a second RViz made the stage change hang, 12/27).
# When the last episode is done, Ctrl+C here; then: bash ops/final10/mgs_sbs_video.sh
PC=$(hostname -s); case $PC in jazz|mirage) SH=$HOME/aditya_il_share;; silverbolt) SH=$HOME/il_share;; esac
K=$SH/final10; cp ops/final10/* $K/ 2>/dev/null; cp ops/jazz/ewan_analysis/score_t038.py $K/
docker exec il_aditya pgrep -f bin/roslaunch >/dev/null && { echo "a roslaunch is running: stop it first (bash ops/final10/final9_stop.sh)"; exit 1; }
bash ops/final10/final10_rw_build.sh | tail -1
docker exec il_aditya bash -c "SC=/root/arena_ws/src/arena/simulation-setup/worlds/gru_learn/scenarios; SU=/root/arena_ws/src/arena/arena-rosnav/arena_bringup/configs/benchmark/suites
for f in \$(grep -o 'file: .*' /root/share/final10/final9_drive.yaml | cut -d' ' -f2); do [ -e \$SC/\$f ] || cp /root/share/final10/\$f \$SC/; [ -e \$SC/\$f ] || { echo missing \$f; exit 1; }; done
cp /root/share/final10/final9_drive.yaml \$SU/ && echo 'suite installed: 9 stages x 2 episodes (same suite as your earlier final-suite drives)'" || exit 1
DISPLAY=:1 xhost +local:root >/dev/null 2>&1
R=/root/il_data/mgs_sbs_$(date +%m%d_%H%M); echo $R > $K/mgs_sbs_last.txt
docker exec il_aditya mkdir -p $R/video
docker exec -d il_aditya bash -c "bash /root/share/final10/mgs_record_desktop.sh $R/video > $R/video/record_view.log 2>&1"
echo "launching on the desktop; data + screen recording -> $R ; when the 18th episode is done, Ctrl+C here"
trap 'true' INT
docker exec -it il_aditya bash -ic "export DISPLAY=:1; roslaunch arena_bringup start_trials.launch man_gap:=true tm_modules:=benchmark benchmark_suite:=final9_drive.yaml ped_vmax:=0.25 record_il:=true il_data_root:=$R il_operator:=Aditya-mahesh"
docker exec il_aditya bash -c "touch $R/video/stop; for i in \$(seq 30); do [ -e $R/video/video_done ] && break; sleep 1; done; ls -la $R/video/screen.mkv; cat $R/il_gap_selection/dgap_*/episodes.csv 2>/dev/null | grep -c '^begin,' | sed 's/^/episodes begun: /'"
echo "next: bash ops/final10/mgs_sbs_video.sh"
