#!/bin/bash
# Collision-cause clip video (MGS shines over DG) from this PC's final suite runs + its latest causes table. Host, niced.
PC=$(hostname -s); case $PC in jazz|mirage) SH=$HOME/aditya_il_share;; silverbolt) SH=$HOME/il_share;; esac
cp ops/final10/make_cause_video.py ops/jazz/ewan_analysis/score_t038.py $SH/final10/
CA=$(ls -dt $SH/final10/causes_${PC}_* | head -1); echo "causes: $CA"
docker exec il_aditya bash -ic "cd /root/share/final10; O=causevideo_nodean_${PC}; A=''
for run in final9ps final9rw; do R=/root/il_data/\${run}_${PC}_rec; S=\$O/scored_\$run; [ -d \$R ] || continue
  [ -e \$S/episodes_\$run.csv ] || for d in \$R/il_gap_selection/dgap_*; do nice -n 19 python3 score_t038.py \$run \$d \$S >/dev/null 2>&1; done
  A=\"\$A \$R:\$S:\$run\"; done
nice -n 19 python3 make_cause_video.py \$O $PC /root/share/final10/$(basename $CA)/contact_causes.csv \$A" 2>&1 | grep -vE "job control|group ID"
docker exec il_aditya chmod -R a+rX /root/share/final10/causevideo_nodean_${PC}
F=$SH/final10/causevideo_nodean_${PC}/mgs_vs_dg_collision_causes_nodean_${PC}.mp4
[ -e $F ] && { ls -la $F; cp $F ~/ && rclone --config ~/aditya_rclone.conf copy ~/$(basename $F) gtonedrive:amended_v6v11_1224/final10v2/ && echo "uploaded: gtonedrive:amended_v6v11_1224/final10v2/$(basename $F)"; }
