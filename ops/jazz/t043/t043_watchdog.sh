#!/bin/bash
# stop the T041 run if move_base_flex dies (known jazz mbf segfault); exits when the run ends
sleep 30
while docker exec il_aditya test ! -e /root/il_data/bestcase_nodyn_rec/video/video_done; do
  if docker exec il_aditya grep -q "move_base_flex.*has died" /root/il_data/bestcase_nodyn_rec_launch.log; then
    echo "$(date) mbf died -> stopping run"; docker exec il_aditya pkill -INT -f benchmark_resume:=true; sleep 15; docker exec il_aditya pkill -f bin/roslaunch; exit 3; fi
  sleep 10
done; echo "$(date) run ended normally"
