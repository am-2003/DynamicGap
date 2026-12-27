#!/bin/bash
# Inside il_aditya: screen-record your desktop (:1, where the drive's own RViz is) while you drive. No extra ROS node or RViz.
# Starts when the task generator is up; stops when $OUT/stop appears.  usage: mgs_record_desktop.sh OUT
OUT=$1; mkdir -p $OUT; source /root/.bashrc_il
until timeout 3 rosnode list 2>/dev/null | grep -q task_generator_node; do sleep .5; [ -e $OUT/stop ] && exit 0; done
date +%s.%N > $OUT/video_start_wall.txt
ffmpeg -y -loglevel error -f x11grab -draw_mouse 1 -framerate 20 -i :1 -c:v libx264 -preset veryfast -crf 22 -pix_fmt yuv420p $OUT/screen.mkv < /dev/null > $OUT/ffmpeg.log 2>&1 & F=$!
until [ -e $OUT/stop ]; do sleep 1; done
kill -INT $F; wait $F; echo done > $OUT/video_done
