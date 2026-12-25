#!/bin/bash
# Build the 9 final stages, then the _ps version of each (Aditya 12/25 14:58: no peds near the goal; every ped whose path comes
# within 5 m of the goal is shifted away as a whole), install the final9ps suite, print before/after. Host.
PC=$(hostname -s)
bash ops/final10/final10_s5_build.sh | tail -1
docker exec il_aditya bash -ic "cd /root/share/final10 && python3 make_pedshift_1225.py \$(grep -o 'file: .*_ps.json' final9ps_${PC}.yaml | cut -d' ' -f2 | sed 's/_ps.json/.json/') | sed 's/_ps.json */ /' && SC=/root/arena_ws/src/arena/simulation-setup/worlds/gru_learn/scenarios && SU=/root/arena_ws/src/arena/arena-rosnav/arena_bringup/configs/benchmark/suites && cp *_ps.json \$SC/ && cp final9ps_${PC}.yaml \$SU/ && md5sum *_ps.json > final9ps.md5 && echo PS INSTALLED" 2>&1 | grep -vE "job control|group ID"
