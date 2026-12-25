#!/bin/bash
# final10 formal run, by hand. On the HOST (jazz or silverbolt), from ~/ops_dynamicgap:  bash ops/final10/final10_start.sh
# Installs the 10 scenarios + this PC's suite into il_aditya (no overwrite), checks setup, then starts the run detached with the
# watchdog. Same setup as T049/T040: static-map global planner, ff 0, VMAX 0.25, projop off, shadow labels, recorded.
set -u
PC=$(hostname -s); case $PC in jazz|mirage) SH=$HOME/aditya_il_share;; silverbolt) SH=$HOME/il_share;; *) echo "run on jazz or silverbolt"; exit 1;; esac
OPS=$(cd "$(dirname "$0")/../.." && pwd); K=$SH/final10; R=/root/il_data/final10_${PC}_rec
mkdir -p $K && cp $OPS/ops/final10/* $K/ && for d in t048 t046 t045; do cp -n $OPS/ops/jazz/$d/scenarios/*.json $K/ 2>/dev/null; done; cp -n $OPS/ops/silverbolt/t034/*.json $K/ 2>/dev/null
echo "== nothing running?"; if docker exec il_aditya pgrep -f "bin/roslaunch" >/dev/null; then echo "a roslaunch is running in il_aditya: stop it first"; exit 1; fi
docker exec il_aditya test -e $R && { echo "$R already exists (run already started?)"; exit 1; }
echo "== install"
docker exec il_aditya bash -c "SC=/root/arena_ws/src/arena/simulation-setup/worlds/gru_learn/scenarios; SU=/root/arena_ws/src/arena/arena-rosnav/arena_bringup/configs/benchmark/suites
for f in \$(awk '{print \$2}' /root/share/final10/final10_scenarios.md5); do cp -n /root/share/final10/\$f \$SC/ 2>/dev/null; done
cd \$SC && md5sum -c /root/share/final10/final10_scenarios.md5 || exit 1
cp -n /root/share/final10/final10_${PC}.yaml \$SU/ && cmp /root/share/final10/final10_${PC}.yaml \$SU/final10_${PC}.yaml && echo suite ok" || { echo "install/md5 check failed: paste this output"; exit 1; }
echo "== setup check"
docker exec il_aditya bash -c 'S=/root/arena_ws/src; grep -n "lp(\"VMAX\"" $S/arena/arena-rosnav/task_generator/task_generator/constants.py | head -1
md5sum $(find $S -name ped_agent.cpp | head -1) $S/arena/simulation-setup/entities/robots/rto/configs/costmaps/global_costmap_params.yaml | cut -c1-12
grep -h "projection_operator" $S/arena/simulation-setup/configs/mbf/local/dgap_local_planner_params.yaml; git -C $S/planners/dynamic_gap branch --show-current'
echo "expect: VMAX 0.25 | 248032250af5 | 1a4b11d6ecec | projection_operator: false | shadow_labels_local"
DISPLAY=:1 xhost +local:root >/dev/null 2>&1 || echo "xhost failed: run 'DISPLAY=:1 xhost +local:root' on the desktop"
echo "== start (detached)"
docker exec -d il_aditya bash /root/share/final10/final10_run.sh $PC
setsid nohup bash $K/final10_watchdog.sh $PC > $K/watchdog_$PC.log 2>&1 < /dev/null &
echo "started. progress:  bash ops/final10/final10_status.sh"
