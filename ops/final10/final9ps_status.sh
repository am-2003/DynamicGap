#!/bin/bash
# progress of the final10 v2 run on this PC (host)
PC=$(hostname -s); R=/root/il_data/final9ps_${PC}_rec
docker exec il_aditya bash -c "n=\$(cat $R/il_gap_selection/dgap_*/episodes.csv 2>/dev/null | grep -c '^reset'); echo \"episodes started: \${n:-0}/(113 jazz, 112 silverbolt)\"; grep -h '^reset' $R/il_gap_selection/dgap_*/episodes.csv 2>/dev/null | tail -1 | cut -d, -f8; ls $R/video/video_done 2>/dev/null && echo FINISHED"
tail -2 ~/il_share/final10/watchdog_ps_$PC.log ~/aditya_il_share/final10/watchdog_ps_$PC.log 2>/dev/null
