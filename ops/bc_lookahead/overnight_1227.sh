#!/bin/bash
# Overnight 12/27, one command per PC, results by 8 am. Host, from ~/ops_dynamicgap:
#   setsid nohup bash ops/bc_lookahead/overnight_1227.sh > ~/overnight_1227.log 2>&1 < /dev/null &
# 1. lookahead BC (la_combo): start it unless it is already running / done; runs until it finishes or 04:15
# 2. no-lookahead BC (nola_combo, same combined data, same epoch as la_combo's pick; trained on jazz, shared via OneDrive):
#    runs until it finishes or 07:30
# 3. scores both (per stage; if time cut a run short, compare on the stages both finished) and uploads
#    ~/overnight_1227_<pc>.txt to OneDrive amended_v6v11_1224/overnight_1227/
# Both evals are recorded and use the restart-on-mbf-crash watchdog. Nothing is deleted: failed starts go to _discarded.
set -u
PC=$(hostname -s); C=il_aditya; RC="rclone --config $HOME/aditya_rclone.conf"; OD=gtonedrive:amended_v6v11_1224
LA_END=$(date -d "04:15" +%s); NOLA_END=$(date -d "07:30" +%s)
NM=/root/il_data/models/combo_nodg_s5_seed0
if [ $PC = jazz ]; then LA_MODEL=/root/il_data/models/combo_la_picked_from_silverbolt/gap_scorer.json; PICK=/root/il_data/models/combo_la_picked_from_silverbolt/pick.json
else LA_MODEL=/root/il_data/models/combo_nodg_la_s5_seed0/picked/gap_scorer.json; PICK=/root/il_data/models/combo_nodg_la_s5_seed0/picked/pick.json; fi
log() { echo "$(date '+%H:%M:%S') $*"; }
cd ~/ops_dynamicgap && git pull -q origin ops
pkill -f "[n]ola_overnight.sh" 2>/dev/null
eps() { bash ops/bc_lookahead/model_eval.sh $1 status 2>/dev/null | sed -n 's/episodes started: //p'; }
running() { pgrep -f "model_eval_watchdog.sh $PC $1 " >/dev/null || docker exec $C pgrep -f "bin/[r]oslaunch" >/dev/null; }
stop_all() { pkill -f "[m]odel_eval_watchdog.sh $PC $1 "; bash ops/final10/final9_stop.sh; docker exec $C bash -c 'pkill -9 -f "[r]osmaster|[r]oscore"; sleep 3'; }
start() {  # NAME MODEL
  local R=/root/il_data/final9eval_$1_${PC}_rec
  stop_all $1 >/dev/null 2>&1
  docker exec $C bash -c "mkdir -p /root/il_data/_discarded; for f in $R ${R}_launch.log; do [ -e \$f ] && mv \$f /root/il_data/_discarded/\$(basename \$f)_failedstart_\$(date +%H%M); done; true"
  bash ops/bc_lookahead/model_eval.sh $1 $2 | tail -4; sleep 120
  log "$1 episodes after 2 min: $(eps $1)"
}
run_until() {  # NAME MODEL DEADLINE: start (or keep running), retry a failed start up to 3 times, stop at the deadline
  local tries=0
  if running $1; then log "$1 already running ($(eps $1) eps)"
  elif docker exec $C test -e /root/il_data/final9eval_$1_${PC}_rec/video/video_done && [ "$(eps $1)" -gt 0 ] 2>/dev/null; then log "$1 already finished"; return
  else start $1 $2; fi
  local t0=$(date +%s)
  while [ $(date +%s) -lt $3 ]; do
    # running but still 0 episodes after 12 min: a stuck start (e.g. the ROS master race) -> clean restart
    if running $1 && [ "$(eps $1)" = 0 ] && [ $(( $(date +%s) - t0 )) -gt 720 ]; then
      tries=$((tries+1)); [ $tries -gt 3 ] && { log "$1 stuck at 0 eps 3 times"; stop_all $1; return; }
      log "$1 stuck at 0 eps for 12 min: clean restart $tries"; start $1 $2; t0=$(date +%s); continue; fi
    if ! running $1; then
      n=$(eps $1); [ "${n:-0}" -gt 0 ] && { log "$1 finished: $n eps"; return; }
      tries=$((tries+1)); [ $tries -gt 3 ] && { log "$1 failed to start 3 times"; return; }
      log "$1 ended with 0 eps: restart $tries"; start $1 $2; t0=$(date +%s)
    fi; sleep 120; done
  log "$1 deadline reached at $(eps $1) eps: stopping"; stop_all $1; sleep 30
}

# control model: jazz trains (beside the eval, a few minutes) and uploads; silverbolt fetches later
if [ $PC = jazz ] && ! docker exec $C test -e $NM; then
  D=$(docker exec $C bash -c 'ls -d /root/il_data/datasets/*plus_hgiwr14* | head -1')
  log "training control on $D"; RUN=combo_nodg_s5_seed0 IL_GROUPS=edges,gvel,robot_vel,goal,waypoint bash ops/bc_lookahead/bc_lookahead.sh train $D | tail -2
fi
docker exec $C test -f $LA_MODEL || log "PROBLEM: no lookahead model at $LA_MODEL"
run_until la_combo $LA_MODEL $LA_END

if [ $PC = jazz ]; then
  until docker exec $C test -f $NM/ckpts/ep0100/gap_scorer.json && ! docker exec $C pgrep -f "[i]l_train" >/dev/null; do sleep 30; done
  T=~/combo_nodg_s5_seed0_up; docker cp $C:$NM $T && $RC copy $T $OD/models/combo_nodg_s5_seed0/ && log "control uploaded"
else
  until $RC lsf $OD/models/combo_nodg_s5_seed0/ckpts/ep0100/ 2>/dev/null | grep -q gap_scorer.json; do sleep 60; done; sleep 60
  T=~/combo_nodg_s5_seed0_dl_$(date +%H%M); $RC copy $OD/models/combo_nodg_s5_seed0 $T && docker exec $C mkdir -p /root/il_data/models && docker cp $T $C:$NM && log "control downloaded"
fi
EP=$(docker exec $C python3 -c "import json;print(json.load(open('$PICK'))['picked'])")
[ "$EP" = valbest ] && NOLA_MODEL=$NM/gap_scorer.json || NOLA_MODEL=$NM/ckpts/$EP/gap_scorer.json
log "lookahead pick $EP -> control $NOLA_MODEL"
run_until nola_combo $NOLA_MODEL $NOLA_END

O=~/overnight_1227_$PC.txt
{ echo "== $PC  lookahead pick: $EP   (DynamicGap on this half: jazz 39/114, silverbolt 55/111; MGS 8/45)"
  echo "== la_combo (with lookahead)"; bash ops/bc_lookahead/model_eval.sh la_combo score
  echo "== nola_combo (no lookahead)"; bash ops/bc_lookahead/model_eval.sh nola_combo score; } > $O 2>&1
cat $O; $RC copy $O $OD/overnight_1227/ && log "results uploaded to OneDrive overnight_1227/"
log "all done"
