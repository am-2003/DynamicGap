#!/bin/bash
# Host watchdog for a model_eval run (Aditya 12/27: evals must carry on after a move_base_flex crash).
# If move_base_flex dies (launch log "has died", or its process gone 60 s after it was seen), the launch is stopped and
# started again with benchmark_resume:=true, so the benchmark continues where it was (the episode running at the crash is
# scored as it ended). At most 8 restarts; restart N logs to <rec>_launch_rN.log and records the screen to <rec>/video_rN/.
# Exits when the current launch's recorder finishes (the run is over).
PC=$1; NAME=$2; MODEL=$3; R=/root/il_data/final9eval_${NAME}_${PC}_rec; LOG=${R}_launch.log; N=0
ARGS="benchmark_launch_file:=start_trials_t041_model.launch tm_modules:=benchmark benchmark_suite:=final9eval_${PC}.yaml ped_vmax:=0.25 learned_gap_scorer:=true learned_gap_scorer_path:=$MODEL record_il:=true il_data_root:=$R il_operator:=model_$NAME"
sleep 60; SEEN=0; MISS=0; DONE=$R/video/video_done
while docker exec il_aditya test ! -e $DONE; do
  dead=0
  docker exec il_aditya grep -q "move_base_flex.*has died" $LOG && dead=1
  if docker exec il_aditya pgrep -f lib/mbf_costmap_nav/mbf_costmap_nav >/dev/null; then SEEN=1; MISS=0
  elif [ $SEEN = 1 ]; then MISS=$((MISS+10)); [ $MISS -ge 60 ] && dead=1; fi
  if [ $dead = 1 ]; then
    N=$((N+1)); echo "$(date) mbf died -> restart $N with benchmark_resume"
    [ $N -gt 8 ] && { echo "$(date) too many restarts, stopping"; docker exec il_aditya pkill -INT -f "bin/[r]oslaunch"; exit 3; }
    docker exec il_aditya bash -c 'pkill -INT -f "bin/[r]oslaunch"; sleep 15; pkill -9 -f "[r]osmaster|[g]zserver|[m]ove_base|[p]edsim|[f]latland"; sleep 3'
    LOG=${R}_launch_r$N.log; V=$R/video_r$N; DONE=$V/video_done
    # the screen recorder stops with the launch: a new one per restart (video_rN/), same Xvfb :95 view
    docker exec -d il_aditya bash -c "mkdir -p $V; cp $R/video/record_view.sh $V/; source /root/.bashrc_il; (pgrep -f 'Xvfb :95' >/dev/null || Xvfb :95 -screen 0 1400x1050x24 &); sleep 2; bash $V/record_view.sh $V second > $V/record_view.log 2>&1"
    docker exec -d il_aditya bash -c "source /root/.bashrc_il; export DISPLAY=:1; roslaunch arena_bringup start_trials_t041_model.launch $ARGS benchmark_resume:=true > $LOG 2>&1"
    SEEN=0; MISS=0; sleep 60; continue
  fi
  sleep 10
done; echo "$(date) run ended (restarts: $N)"
