#!/bin/bash
# final10 v2 DynamicGap run, by hand. HOST (jazz or silverbolt), from ~/ops_dynamicgap:  bash ops/final10/final10v2b_start.sh
# Builds the s3/s4/f1 stages (final10_s4_build.sh), installs Dean g1 + head-on, checks setup, starts detached + watchdog.
# Setup as the formal final10 run: static-map global planner, ff 0, VMAX 0.25, projop off, shadow labels, recorded.
set -u
PC=$(hostname -s); case $PC in jazz|mirage) SH=$HOME/aditya_il_share;; silverbolt) SH=$HOME/il_share;; *) echo "run on jazz or silverbolt"; exit 1;; esac
OPS=$(cd "$(dirname "$0")/../.." && pwd); cd $OPS; K=$SH/final10; R=/root/il_data/final10v2b_${PC}_rec
echo "== nothing running?"; if docker exec il_aditya pgrep -f "bin/roslaunch" >/dev/null; then echo "a roslaunch is running in il_aditya: stop it first"; exit 1; fi
docker exec il_aditya test -e $R && { echo "$R already exists (run already started?)"; exit 1; }
echo "== build + install"; bash ops/final10/final10_s4_build.sh | tail -3  # same deterministic s3/s4/f1 files as v2
docker exec il_aditya bash -c "SC=/root/arena_ws/src/arena/simulation-setup/worlds/gru_learn/scenarios; SU=/root/arena_ws/src/arena/arena-rosnav/arena_bringup/configs/benchmark/suites; Y=/root/share/final10/final10v2b_${PC}.yaml
for f in \$(grep -o 'file: .*' \$Y | cut -d' ' -f2); do cp /root/share/final10/\$f \$SC/ 2>/dev/null; cmp -s /root/share/final10/\$f \$SC/\$f || { echo \"PROBLEM \$f\"; exit 1; }; done
cp \$Y \$SU/ && echo \"suite ok: \$(grep -c 'name:' \$Y) stages, \$(grep -o 'episodes: [0-9]*' \$Y | awk '{s+=\$2} END {print s}') episodes\"" || { echo "install failed: paste this output"; exit 1; }
echo "== setup check"
docker exec il_aditya bash -c 'S=/root/arena_ws/src; grep -n "lp(\"VMAX\"" $S/arena/arena-rosnav/task_generator/task_generator/constants.py | head -1
md5sum $(find $S -name ped_agent.cpp | head -1) $S/arena/simulation-setup/entities/robots/rto/configs/costmaps/global_costmap_params.yaml | cut -c1-12
grep -h "projection_operator" $S/arena/simulation-setup/configs/mbf/local/dgap_local_planner_params.yaml; git -C $S/planners/dynamic_gap branch --show-current'
echo "expect: VMAX 0.25 | 248032250af5 | 1a4b11d6ecec | projection_operator: false | shadow_labels_local"
DISPLAY=:1 xhost +local:root >/dev/null 2>&1 || echo "xhost failed: run 'DISPLAY=:1 xhost +local:root' on the desktop"
echo "== start (detached)"
docker exec -d il_aditya bash /root/share/final10/final10v2b_run.sh $PC
setsid nohup bash $K/final10v2b_watchdog.sh $PC > $K/watchdog_v2b_$PC.log 2>&1 < /dev/null &
echo "started (~1.5-2 h). progress:  bash ops/final10/final10v2b_status.sh"
