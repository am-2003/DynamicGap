#!/bin/bash
# Build the 6 spread (_s2) stages in il_aditya and install them + the s1 suites. Host, from ~/ops_dynamicgap.
PC=$(hostname -s); case $PC in jazz|mirage) SH=$HOME/aditya_il_share;; silverbolt) SH=$HOME/il_share;; esac
K=$SH/final10; mkdir -p $K; cp ops/final10/* $K/; for d in t048 t046 t045; do cp -n ops/jazz/$d/scenarios/*.json $K/ 2>/dev/null; done
docker exec il_aditya bash -ic "cd /root/share/final10 && python3 make_scatter_1224.py >/dev/null && python3 make_spread_1224.py && SC=/root/arena_ws/src/arena/simulation-setup/worlds/gru_learn/scenarios && SU=/root/arena_ws/src/arena/arena-rosnav/arena_bringup/configs/benchmark/suites && cp *_s2.json \$SC/ && cp final10_amended2_drive.yaml \$SU/ && md5sum *_s2.json > final10_s2.md5 && echo INSTALLED" 2>&1 | grep -vE "job control|group ID"
