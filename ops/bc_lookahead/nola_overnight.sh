#!/bin/bash
# Overnight control model (Aditya 12/27 00:56): the same BC on the same combined data (mgs1222 + hg_iwr_r14) WITHOUT the
# lookahead, evaluated on the final suite exactly like la_combo, on both PCs, to finish before 8 am. No checkpoint selection
# (no time for ~4 h of it): the control uses the SAME epoch as la_combo's pick (valbest if that was valbest), a matched pair.
# Host, from ~/ops_dynamicgap, detached:  nohup bash ops/bc_lookahead/nola_overnight.sh > ~/nola_overnight.log 2>&1 &
#  jazz:       trains combo_nodg_s5_seed0 (a few minutes, now), uploads it to OneDrive
#  silverbolt: downloads it when it appears
#  both:       wait until this PC's la_combo eval has finished, then model_eval.sh nola_combo <matched checkpoint>
set -u
PC=$(hostname -s); C=il_aditya; M=/root/il_data/models/combo_nodg_s5_seed0; RC="rclone --config $HOME/aditya_rclone.conf"
OD=gtonedrive:amended_v6v11_1224/models/combo_nodg_s5_seed0
log() { echo "$(date '+%H:%M:%S') $*"; }
cd ~/ops_dynamicgap
if [ $PC = jazz ]; then
  if ! docker exec $C test -f $M/ckpts/ep0100/gap_scorer.json; then
    D=$(docker exec $C bash -c 'ls -d /root/il_data/datasets/*plus_hgiwr14* | head -1'); [ -n "$D" ] || { log "no combined dataset (*plus_hgiwr14*) on jazz"; exit 1; }
    docker exec $C test -e $M || { log "training control on $D"; RUN=combo_nodg_s5_seed0 IL_GROUPS=edges,gvel,robot_vel,goal,waypoint bash ops/bc_lookahead/bc_lookahead.sh train $D; }
    until docker exec $C test -f $M/ckpts/ep0100/gap_scorer.json && ! docker exec $C pgrep -f "[i]l_train" >/dev/null; do sleep 30; done
  fi
  log "control trained"; docker exec $C tail -2 /root/il_data/models/combo_nodg_s5_seed0_train.log
  T=~/combo_nodg_s5_seed0_$(date +%H%M); docker cp $C:$M $T && $RC copy $T $OD/ && log "uploaded control to OneDrive"
  PICK=/root/il_data/models/combo_la_picked_from_silverbolt/pick.json
else
  until $RC lsf $OD/ckpts/ep0100/ 2>/dev/null | grep -q gap_scorer.json; do sleep 120; done; sleep 30
  T=~/combo_nodg_s5_seed0_dl; $RC copy $OD $T && docker exec $C mkdir -p /root/il_data/models && docker cp $T $C:$M && log "control downloaded"
  PICK=/root/il_data/models/combo_nodg_la_s5_seed0/picked/pick.json
fi
R=/root/il_data/final9eval_la_combo_${PC}_rec
log "waiting for this PC's la_combo eval to finish"
until docker exec $C test -d $R && ! pgrep -f "model_eval_watchdog.sh $PC la_combo" >/dev/null && ! docker exec $C pgrep -f "bin/[r]oslaunch" >/dev/null; do sleep 120; done
sleep 30
EP=$(docker exec $C python3 -c "import json;print(json.load(open('$PICK'))['picked'])")
if [ "$EP" = valbest ]; then MODEL=$M/gap_scorer.json; else MODEL=$M/ckpts/$EP/gap_scorer.json; fi
log "la_combo pick: $EP -> control checkpoint $MODEL"
docker exec $C test -f $MODEL || { log "no control checkpoint $MODEL"; exit 1; }
bash ops/final10/final9_stop.sh >/dev/null 2>&1; docker exec $C bash -c 'pkill -9 -f "[r]osmaster"; sleep 2'
bash ops/bc_lookahead/model_eval.sh nola_combo $MODEL
log "done starting nola_combo"
