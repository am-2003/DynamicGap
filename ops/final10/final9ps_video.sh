#!/bin/bash
# 1x stitched DynamicGap video of the final9ps suite (no peds near the goal) from this PC's final9ps run (host). Niced.
# runs (host). Niced. Output -> share/final10/psvideo_<PC>/ and OneDrive (from a copy in ~, for snap rclone).
PC=$(hostname -s); case $PC in jazz|mirage) SH=$HOME/aditya_il_share;; silverbolt) SH=$HOME/il_share;; esac
cp ops/final10/make_ps_video.py ops/jazz/ewan_analysis/score_t038.py $SH/final10/
docker exec il_aditya bash -c "ls /root/il_data/final9ps_${PC}_rec/video/video_done >/dev/null 2>&1 || echo 'final9ps run not finished: video uses the episodes done so far'"
docker exec il_aditya bash -ic "cd /root/share/final10; O=psvideo_${PC}; A=''
for run in final9ps final9rw; do R=/root/il_data/\${run}_${PC}_rec; S=\$O/scored_\$run; [ -d \$R ] || continue
  [ -e \$S/episodes_\$run.csv ] || for d in \$R/il_gap_selection/dgap_*; do nice -n 19 python3 score_t038.py \$run \$d \$S >/dev/null 2>&1; done
  A=\"\$A \$R:\$S:\$run\"; done
nice -n 19 python3 make_ps_video.py \$O $PC \$A" 2>&1 | grep -vE "job control|group ID"
docker exec il_aditya chmod -R a+rX /root/share/final10/psvideo_${PC}
F=$SH/final10/psvideo_${PC}/final9ps_dg_stitched_1x_${PC}.mp4
[ -e $F ] && { ls -la $F; cp $F ~/ && rclone --config ~/aditya_rclone.conf copy ~/$(basename $F) gtonedrive:amended_v6v11_1224/final10v2/ && echo "uploaded: gtonedrive:amended_v6v11_1224/final10v2/$(basename $F)"; }
