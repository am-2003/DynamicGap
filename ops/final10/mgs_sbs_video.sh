#!/bin/bash
# Stitch the MGS vs DynamicGap side-by-side video from your last mgs_sbs_drive.sh session and this PC's DynamicGap final-suite
# recordings (final9ps + final9rw), then upload it to OneDrive (amended_v6v11_1224/final10v2/). Host, from ~/ops_dynamicgap.
# usage: bash ops/final10/mgs_sbs_video.sh [mgs data dir]
PC=$(hostname -s); case $PC in jazz|mirage) SH=$HOME/aditya_il_share;; silverbolt) SH=$HOME/il_share;; esac
K=$SH/final10; cp ops/final10/make_sbs_video.py ops/jazz/ewan_analysis/score_t038.py $K/
M=${1:-$(cat $K/mgs_sbs_last.txt)}; O=sbsvideo_${PC}_$(date +%m%d_%H%M); echo "MGS: $M  ->  $K/$O"
docker exec il_aditya bash -ic "cd /root/share/final10; A=''; for run in final9ps final9rw; do R=/root/il_data/\${run}_${PC}_rec; [ -d \$R ] && A=\"\$A \$R:\$run\"; done
nice -n 19 python3 make_sbs_video.py $O $PC $M \$A" 2>&1 | grep -vE "job control|group ID"
docker exec il_aditya chmod -R a+rX /root/share/final10/$O
F=$K/$O/mgs_vs_dynamicgap_sbs_${PC}.mp4
[ -e $F ] && { ls -la $F; cp $F ~/ && rclone --config ~/aditya_rclone.conf copy ~/$(basename $F) gtonedrive:amended_v6v11_1224/final10v2/ && echo "uploaded: gtonedrive:amended_v6v11_1224/final10v2/$(basename $F)"; }
