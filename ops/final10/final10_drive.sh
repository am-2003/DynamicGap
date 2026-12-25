#!/bin/bash
# Drive the final10 stages yourself (manual gap selection). Host, from ~/ops_dynamicgap, at the PC's desktop (RViz opens on :1).
# Same sim setup as the formal run (static-map global planner, ff 0, VMAX 0.25, projop off). Records your session (record_il).
PC=$(hostname -s); case $PC in jazz|mirage) SH=$HOME/aditya_il_share;; silverbolt) SH=$HOME/il_share;; esac
K=$SH/final10; mkdir -p $K; cp ops/final10/* $K/; for d in t048 t046 t045; do cp -n ops/jazz/$d/scenarios/*.json $K/ 2>/dev/null; done; cp -n ops/silverbolt/t034/*.json $K/ 2>/dev/null
docker exec il_aditya pgrep -f bin/roslaunch >/dev/null && { echo "a roslaunch is running: stop it first (bash ops/final10/final10_stop.sh)"; exit 1; }
docker exec il_aditya bash -c "SC=/root/arena_ws/src/arena/simulation-setup/worlds/gru_learn/scenarios; SU=/root/arena_ws/src/arena/arena-rosnav/arena_bringup/configs/benchmark/suites
for f in \$(grep -o 'file: .*' /root/share/final10/final10_drive.yaml | cut -d' ' -f2); do cp -n /root/share/final10/\$f \$SC/; [ -e \$SC/\$f ] || { echo missing \$f; exit 1; }; done
cp -n /root/share/final10/final10_drive.yaml \$SU/ && echo installed" || exit 1
DISPLAY=:1 xhost +local:root >/dev/null 2>&1
R=/root/il_data/final10_drive_$(date +%m%d_%H%M)
echo "launching on the desktop; data -> $R ; stop with Ctrl+C here"
docker exec -it il_aditya bash -ic "export DISPLAY=:1; roslaunch arena_bringup start_trials.launch man_gap:=true tm_modules:=benchmark benchmark_suite:=final10_drive.yaml ped_vmax:=0.25 record_il:=true il_data_root:=$R il_operator:=Aditya-mahesh"
