#!/bin/bash
# quick test of the Dean v7 stages with the slower wall (vmax 0.62): 2 stages x 3 episodes. Host, from ~/ops_dynamicgap.
PC=$(hostname -s); case $PC in jazz|mirage) SH=$HOME/aditya_il_share;; silverbolt) SH=$HOME/il_share;; esac
K=$SH/final10; R=/root/il_data/final10_walltest_${PC}_rec; cp ops/final10/* $K/
docker exec il_aditya pgrep -f bin/roslaunch >/dev/null && { echo "a roslaunch is running: run final10_stop.sh first"; exit 1; }
docker exec il_aditya bash -c "SC=/root/arena_ws/src/arena/simulation-setup/worlds/gru_learn/scenarios; SU=/root/arena_ws/src/arena/arena-rosnav/arena_bringup/configs/benchmark/suites
cp -n /root/share/final10/*_w062.json \$SC/ && cd \$SC && md5sum -c /root/share/final10/final10_walltest.md5 && cp -n /root/share/final10/final10_walltest.yaml \$SU/ && echo installed" || exit 1
DISPLAY=:1 xhost +local:root >/dev/null 2>&1
docker exec -d il_aditya bash -c "sed -e 's#final10_\${PC}_rec#final10_walltest_\${PC}_rec#' -e 's#final10_\${PC}.yaml#final10_walltest.yaml#' /root/share/final10/final10_run.sh > /tmp/walltest_run.sh && bash /tmp/walltest_run.sh $PC"
echo "started (~8 min). Score when finished:  bash ops/final10/final10_walltest_score.sh"
