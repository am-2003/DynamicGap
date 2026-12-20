#!/bin/bash
# T022 (jazz): base_bc (aditya_ewan_r0_retrain_seed2) on 4 suites, one after the other, each recorded on Xvfb :95 (MODE own, like T019),
# then scored with score_explore.py (T016 scorer + local crowd / speed timeline). Runs inside il_aditya, detached.
# A planner crash ends that suite's launch (not restarted); the next suite runs.
R=/root/il_data/base_bc_explore
M=/root/il_data/models/aditya_ewan_r0_retrain_seed2/gap_scorer.json
LOG=$R/driver.log
say(){ echo "$(date '+%F %T') $*" >> $LOG; }
SUITES="il_crowd_v1:il_crowd_v1_le75.yaml:8 il_crowd_v2:il_crowd_v2_le75.yaml:4 il_kept_v2:il_kept_v2.yaml:14 il_dgap_fail_v2:il_dgap_fail_v2.yaml:9"
say "driver start"
for S in $SUITES; do
  N=${S%%:*}; rest=${S#*:}; SUITE=${rest%%:*}; NST=${rest##*:}
  D=$R/$N; mkdir -p $D/video
  if pgrep -f "bin/[r]oslaunch" >/dev/null; then say "$N: a roslaunch is already running, stopping the driver"; exit 1; fi
  Xvfb :95 -screen 0 1400x1050x24 > $D/video/xvfb.log 2>&1 & X=$!
  sleep 3
  cp $R/record_view.sh $D/video/
  bash $D/video/record_view.sh $D/video own > $D/video/record_view.log 2>&1 &
  say "$N: launching $SUITE ($NST stages), Xvfb pid $X"
  T0=$(date +%s)
  DISPLAY=:95 IL_SOFTWARE_GL=1 LIBGL_ALWAYS_SOFTWARE=1 QT_QPA_PLATFORM=xcb DISABLE_ROS1_EOL_WARNINGS=1 \
    roslaunch arena_bringup start_trials.launch learned_gap_scorer:=true learned_gap_scorer_path:=$M \
      tm_modules:=benchmark benchmark_suite:=$SUITE ped_vmax:=0.25 record_il:=true \
      il_data_root:=$D il_operator:=model_base_bc > $R/${N}_launch.log 2>&1 < /dev/null &
  CAP=$(( NST * 1500 + 900 ))   # wall cap: 180 s stages at RTF ~0.12 (never expected at <=75 peds)
  crashed=""
  while [ ! -f $D/video/video_done ]; do
    sleep 10
    if [ -z "$crashed" ]; then
      c=$(grep "process has died" $R/${N}_launch.log | grep -v "\[master\]" | grep -v "exit code -15" | grep -v "exit code -2," | grep -v "exit code 0," | head -1)
      if [ -n "$c" ]; then crashed=1; say "$N: CRASH: $c ; stopping this launch"; sleep 5; pkill -INT -f "bin/[r]oslaunch"; fi
    fi
    if [ $(( $(date +%s) - T0 )) -gt $CAP ] && [ -z "$capped" ]; then capped=1; say "$N: wall cap ${CAP}s reached, stopping"; pkill -INT -f "bin/[r]oslaunch"; fi
    if [ $(( $(date +%s) - T0 )) -gt $(( CAP + 300 )) ]; then say "$N: launch did not stop; stopping the driver"; exit 1; fi
  done
  capped=""
  say "$N: launch ended after $(( $(date +%s) - T0 )) s wall"
  sleep 5; kill $X 2>/dev/null; wait $X 2>/dev/null; sleep 3
done
say "runs done; scoring"
for S in $SUITES; do
  N=${S%%:*}; D=$R/$N
  SES=$(ls -d $D/il_gap_selection/*/ 2>/dev/null | while read s; do echo "$(du -s "$s" | cut -f1) $s"; done | sort -n | tail -1 | cut -d" " -f2)
  [ -z "$SES" ] && { say "$N: no session"; continue; }
  say "$N: scoring $SES"
  python3 $R/score_explore.py "$SES" $D/metrics.csv $D/video/video_start_wall.txt >> $R/${N}_score.log 2>&1 || say "$N: scorer failed"
done
say "ALL DONE"
echo done > $R/ALL_DONE
