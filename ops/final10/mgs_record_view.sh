#!/bin/bash
# Inside il_aditya: screen-record an extra RViz on Xvfb :95 (the same view, size and rate as the DynamicGap final-suite recordings)
# while you drive. Keeps RViz alive across the benchmark's relaunch. Stops when $OUT/stop appears.  usage: mgs_record_view.sh OUT
OUT=$1; mkdir -p $OUT; export IL_SOFTWARE_GL=1; source /root/.bashrc_il
pgrep -f "Xvfb :95" >/dev/null || { Xvfb :95 -screen 0 1400x1050x24 > $OUT/xvfb95.log 2>&1 & sleep 2; }
export DISPLAY=:95
until timeout 3 rosnode list 2>/dev/null | grep -q task_generator_node; do sleep .5; [ -e $OUT/stop ] && exit 0; done
date +%s.%N > $OUT/video_start_wall.txt
ffmpeg -y -loglevel error -f x11grab -draw_mouse 0 -video_size 1400x1050 -framerate 20 -i :95 -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p $OUT/screen.mkv < /dev/null > $OUT/ffmpeg.log 2>&1 & F=$!
while [ ! -e $OUT/stop ]; do
  if timeout 3 rosnode list 2>/dev/null | grep -q task_generator_node && ! timeout 3 rosnode list 2>/dev/null | grep -q rviz_recording; then
    pkill -f "__name:=[r]viz_recording"; sleep 1
    /opt/ros/noetic/lib/rviz/rviz -d "$(rospack find dynamic_gap)/rviz/arena.rviz" __name:=rviz_recording >> $OUT/rviz_recording.log 2>&1 &
    sleep 8
  fi; sleep 2; done
kill -INT $F; wait $F; pkill -f "__name:=[r]viz_recording"; echo done > $OUT/video_done
