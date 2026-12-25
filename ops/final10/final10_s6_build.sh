#!/bin/bash
# Build everything up to pinned_m1_s5, then pinned_s5 (Aditya 12/25 13:31: pinned still had peds near the goal) and install
# the v4 suite; then list peds within 5 m of the goal for every stage of the suite. Host.
PC=$(hostname -s)
bash ops/final10/final10_s5_build.sh | tail -1
docker exec il_aditya bash -ic "cd /root/share/final10 && python3 make_goalclear_1225.py amended_1224_9_pinned_v4bc7 s3 && SC=/root/arena_ws/src/arena/simulation-setup/worlds/gru_learn/scenarios && SU=/root/arena_ws/src/arena/arena-rosnav/arena_bringup/configs/benchmark/suites && cp amended_1224_9_pinned_v4bc7_s5.json \$SC/ && cp final10v4_${PC}.yaml \$SU/ && echo S6 INSTALLED
echo '== peds near the goal, final suite (formal stages)'; cat final10v2_${PC}.yaml final10v4_${PC}.yaml | sed 's/pinned_v4bc7_s3.json/pinned_v4bc7_s5.json/; s/pinned_v4bc7_m1_s4.json/pinned_v4bc7_m1_s5.json/' | grep -v col_headon > /tmp/suite_final.yaml; python3 check_goal_1225.py /tmp/suite_final.yaml | sort -u" 2>&1 | grep -vE "job control|group ID"
