#!/bin/bash
# Stitched DynamicGap video of the final10 v2 suite from this PC's v2 run (host, from ~/ops_dynamicgap). Runs niced
# (nice 19, 2 threads) so it barely touches a sim running alongside. Output -> share/final10/v2video_<PC>/ and OneDrive.
PC=$(hostname -s); case $PC in jazz|mirage) SH=$HOME/aditya_il_share;; silverbolt) SH=$HOME/il_share;; esac
cp ops/final10/make_v2video.py ops/jazz/ewan_analysis/score_t038.py $SH/final10/
docker exec il_aditya bash -ic "cd /root/share/final10; R=/root/il_data/final10v2_${PC}_rec; O=v2video_${PC}; S=\$O/scored
[ -e \$S/episodes_v2$PC.csv ] || for d in \$R/il_gap_selection/dgap_*; do nice -n 19 python3 score_t038.py v2$PC \$d \$S >/dev/null 2>&1; done
nice -n 19 python3 make_v2video.py \$R \$S v2$PC \$O $PC" 2>&1 | grep -vE "job control|group ID"
F=$SH/final10/v2video_${PC}/final10v2_dg_stitched_${PC}.mp4
docker exec il_aditya chmod -R a+rX /root/share/final10/v2video_${PC}
[ -e $F ] && { ls -la $F; cp $F ~/ && rclone --config ~/aditya_rclone.conf copy ~/$(basename $F) gtonedrive:amended_v6v11_1224/final10v2/ && echo "uploaded: gtonedrive:amended_v6v11_1224/final10v2/$(basename $F)"; }
