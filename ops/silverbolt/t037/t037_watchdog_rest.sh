#!/bin/bash
# T037 rest (after the mbf crash in episode 35; data root and suite only). silverbolt: T036 watchdog, data paths only. T036: T035 watchdog, data paths only. T035: T032 watchdog, data paths only. T032: jazz t044_watchdog.sh with only the data paths changed. T044: copy of t043_watchdog.sh (stop the run if move_base_flex dies; exits when the run ends) plus a process check:
# in T043 attempt 1 mbf segfaulted at 11:27:14 but "has died" only reached the launch log at shutdown, so the grep missed it.
# Extra rule: once mbf_costmap_nav has been seen, if it is absent for 60 s in a row -> same stop action.
sleep 30
SEEN=0; MISS=0
while docker exec il_aditya test ! -e /root/il_data/t037_merged_silverbolt_rec_rest/video/video_done; do
  if docker exec il_aditya grep -q "move_base_flex.*has died" /root/il_data/t037_merged_silverbolt_rec_rest_launch.log; then
    echo "$(date) mbf died (launch log) -> stopping run"; docker exec il_aditya pkill -INT -f benchmark_resume:=true; sleep 15; docker exec il_aditya pkill -f bin/roslaunch; exit 3; fi
  if docker exec il_aditya pgrep -f lib/mbf_costmap_nav/mbf_costmap_nav >/dev/null; then SEEN=1; MISS=0
  elif [ $SEEN = 1 ]; then MISS=$((MISS+10))
    if [ $MISS -ge 60 ]; then
      echo "$(date) mbf_costmap_nav process gone for ${MISS}s -> stopping run"; docker exec il_aditya pkill -INT -f benchmark_resume:=true; sleep 15; docker exec il_aditya pkill -f bin/roslaunch; exit 4; fi
  fi
  sleep 10
done; echo "$(date) run ended normally"
