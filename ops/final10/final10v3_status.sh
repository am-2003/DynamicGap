#!/bin/bash
# progress of the final10 v2 run on this PC (host)
PC=$(hostname -s); R=/root/il_data/final10v3_${PC}_rec
docker exec il_aditya bash -c "n=\$(cat $R/il_gap_selection/dgap_*/episodes.csv 2>/dev/null | grep -c '^reset'); echo \"episodes started: \${n:-0}/(13 jazz, 12 silverbolt)\"; grep -h '^reset' $R/il_gap_selection/dgap_*/episodes.csv 2>/dev/null | tail -1 | cut -d, -f8; ls $R/video/video_done 2>/dev/null && echo FINISHED"
tail -2 ~/il_share/final10/watchdog_v3_$PC.log ~/aditya_il_share/final10/watchdog_v3_$PC.log 2>/dev/null
