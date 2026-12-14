#!/bin/bash
# record_view.sh OUT MODE : records display :95 during one benchmark run.
# MODE own: the run's own RViz is on :95. MODE second: open an extra RViz there (the run's is on the desk screen).
OUT=$1; export IL_SOFTWARE_GL=1; source /root/.bashrc_il; export DISPLAY=:95
until timeout 3 rosparam get /benchmark_resume 2>/dev/null | grep -q true; do sleep .3; done
if [ "$2" = second ]; then
  until timeout 3 rosnode list 2>/dev/null | grep -q task_generator_node; do sleep .3; done
  /opt/ros/noetic/lib/rviz/rviz -d "$(rospack find dynamic_gap)/rviz/arena.rviz" __name:=rviz_recording > "$OUT/rviz_recording.log" 2>&1 & R=$!
fi
date +%s.%N > "$OUT/video_start_wall.txt"
ffmpeg -y -loglevel error -f x11grab -draw_mouse 0 -video_size 1400x1050 -framerate 20 -i :95 -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p "$OUT/screen.mkv" < /dev/null > "$OUT/ffmpeg.log" 2>&1 & F=$!
while pgrep -f "bin/[r]oslaunch" >/dev/null; do sleep 1; done
kill -INT $F; wait $F; [ -n "$R" ] && kill $R 2>/dev/null
echo done > "$OUT/video_done"
