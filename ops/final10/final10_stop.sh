#!/bin/bash
# stop this PC's final10 run cleanly and move its data aside (no deletion). Host. Usage: bash ops/final10/final10_stop.sh [tag]
PC=$(hostname -s); TAG=${1:-stopped}; R=/root/il_data/final10_${PC}_rec
pkill -f final10_watchdog.sh
docker exec il_aditya pkill -INT -f benchmark_resume:=true; sleep 15; docker exec il_aditya pkill -f bin/roslaunch; sleep 3
docker exec il_aditya pkill -f final10_labels_keeper.sh; docker exec il_aditya pkill -f il_score_labels; docker exec il_aditya pkill -f record_view.sh; docker exec il_aditya pkill -INT -f "ffmpeg.*final10" ; sleep 3
docker exec il_aditya bash -c "mkdir -p /root/il_data/_discarded && for p in $R ${R}_launch.log; do [ -e \$p ] && mv \$p /root/il_data/_discarded/\$(basename \$p)_$TAG; done; ls /root/il_data/_discarded | grep final10"
docker exec il_aditya pgrep -af "roslaunch|record_view|il_score_labels|final10" | head -3 || echo "all stopped"
