#!/bin/bash
# Build the s3/s4/f1 stages, then pinned_m1_s5 (Abdel 12/25: no peds within 5 m of the goal), and install the v3 suite. Host.
PC=$(hostname -s); case $PC in jazz|mirage) SH=$HOME/aditya_il_share;; silverbolt) SH=$HOME/il_share;; esac
bash ops/final10/final10_s4_build.sh | tail -1
docker exec il_aditya bash -ic "cd /root/share/final10 && python3 make_goalclear_1225.py && SC=/root/arena_ws/src/arena/simulation-setup/worlds/gru_learn/scenarios && SU=/root/arena_ws/src/arena/arena-rosnav/arena_bringup/configs/benchmark/suites && cp amended_1224_9_pinned_v4bc7_m1_s5.json \$SC/ && cp final10v3_${PC}.yaml \$SU/ && echo S5 INSTALLED" 2>&1 | grep -vE "job control|group ID"
