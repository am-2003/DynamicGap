#!/bin/bash
# Build the 9 final stages, then the goal-clearance (_gc) version of each (Aditya 12/25: peds >= 3 m from the goal), install
# the final9gc suite and print peds near the goal before/after. Host.
PC=$(hostname -s)
bash ops/final10/final10_s5_build.sh | tail -1
docker exec il_aditya bash -ic "cd /root/share/final10 && python3 make_goalclear_all_1225.py \$(grep -o 'file: .*' final9gc_${PC}.yaml | cut -d' ' -f2 | sed 's/_gc.json/.json/') | sed 's/_gc.json.*before/ before/' && SC=/root/arena_ws/src/arena/simulation-setup/worlds/gru_learn/scenarios && SU=/root/arena_ws/src/arena/arena-rosnav/arena_bringup/configs/benchmark/suites && cp *_gc.json \$SC/ && cp final9gc_${PC}.yaml \$SU/ && md5sum *_gc.json > final9gc.md5 && echo GC INSTALLED" 2>&1 | grep -vE "job control|group ID"
