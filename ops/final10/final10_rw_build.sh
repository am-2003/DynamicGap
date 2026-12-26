#!/bin/bash
# Build the _ps stages, then the reworked (_rw) boxed-in, midcross, boxed-in mirrored; install the rw test + drive suites. Host.
PC=$(hostname -s)
bash ops/final10/final10_ps_build.sh | tail -1
docker exec il_aditya bash -ic "cd /root/share/final10 && python3 make_rework_1225.py amended_1224_10_boxedin_bc4v3bc8_s3_ps.json amended_1224_2_midcross_v6_s3_ps.json amended_1224_10_boxedin_bc4v3bc8_m1_s3_ps.json && SC=/root/arena_ws/src/arena/simulation-setup/worlds/gru_learn/scenarios && SU=/root/arena_ws/src/arena/arena-rosnav/arena_bringup/configs/benchmark/suites && cp *_rw.json \$SC/ && cp final9rw_test.yaml final9rw_drive.yaml final9rw_${PC}.yaml final9_drive.yaml \$SU/ && echo RW INSTALLED" 2>&1 | grep -vE "job control|group ID"
