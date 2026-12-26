#!/bin/bash
# DG contact-cause analysis on this PC's final suite runs (final9ps + final9rw). Host. Niced; fine to run alongside other work.
PC=$(hostname -s); case $PC in jazz|mirage) SH=$HOME/aditya_il_share;; silverbolt) SH=$HOME/il_share;; esac
cp ops/final10/contact_causes_1226.py $SH/final10/; T=$(date +%m%d_%H%M)
docker exec il_aditya bash -ic "cd /root/share/final10 && nice -n 19 python3 contact_causes_1226.py causes_${PC}_$T /root/il_data/final9ps_${PC}_rec /root/il_data/final9rw_${PC}_rec" 2>&1 | grep -vE "job control|group ID"
docker exec il_aditya chmod -R a+rX /root/share/final10/causes_${PC}_$T
cp -r $SH/final10/causes_${PC}_$T ~/ && rclone --config ~/aditya_rclone.conf copy ~/causes_${PC}_$T gtonedrive:amended_v6v11_1224/final10v2/results/causes_${PC}_$T/ && echo "uploaded: results/causes_${PC}_$T/"
