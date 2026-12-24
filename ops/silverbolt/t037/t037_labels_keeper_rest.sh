#!/bin/bash
# T037 rest (after the mbf crash in episode 35; data root and suite only). silverbolt: T036 labels_keeper.sh with the data path changed. T036: T035 labels_keeper.sh with the data path changed. T035: T032 labels_keeper.sh with the data path changed (copy of jazz T043 labels_keeper.sh, data path only): keep `rosrun dynamic_gap il_score_labels __ns:=/rto` running once /benchmark_resume is true;
# restart it when it dies or the rosmaster is replaced (benchmark stage relaunch). Exits when video_done appears.
source /root/.bashrc_il 2>/dev/null; source /root/arena_ws/devel/setup.bash
OUT=/root/il_data/t037_merged_silverbolt_rec_rest; LOG=$OUT/il_score_labels.log; M=""; P=""
while [ ! -e $OUT/video/video_done ]; do
  CM=$(pgrep -f "bin/rosmaster" | head -1)
  if [ -n "$P" ] && { [ "$CM" != "$M" ] || ! kill -0 $P 2>/dev/null; }; then
    echo "$(date) labels node $P: master $M->$CM or died, restarting" >> $LOG; kill $P 2>/dev/null; P=""; fi
  if [ -z "$P" ] && [ -n "$CM" ] && timeout 3 rosparam get /benchmark_resume 2>/dev/null | grep -q true; then
    rosrun dynamic_gap il_score_labels __ns:=/rto >> $LOG 2>&1 & P=$!; M=$CM; echo "$(date) started labels node $P (master $M)" >> $LOG; fi
  sleep 2
done
[ -n "$P" ] && kill $P 2>/dev/null; echo "$(date) keeper done" >> $LOG
