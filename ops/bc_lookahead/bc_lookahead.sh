#!/bin/bash
# Two-step gap lookahead BC model (branch bc_lookahead of am-2003/DynamicGap), on jazz. Host, from ~/ops_dynamicgap.
#   bash ops/bc_lookahead/bc_lookahead.sh build        add the lookahead to the planner in il_aditya (local branch
#                                                       shadow_lookahead = current branch + the lookahead commit) and rebuild
#   bash ops/bc_lookahead/bc_lookahead.sh dataset      build the dataset from Aditya's MGS drives of the final suite
#                                                       (/root/il_data/mgs_final9_*, 12/26) -> /root/il_data/datasets/mgs_final9_1226
#   bash ops/bc_lookahead/bc_lookahead.sh train [DATA]  train, same settings as mgs1222_nodg_s5 + the lookahead input group,
#                                                       a checkpoint every 5 epochs (detached; log in the run folder)
#   bash ops/bc_lookahead/bc_lookahead.sh pick1         closed-loop checkpoint selection round 1: every checkpoint + valbest,
#                                                       8 episodes each on il_select_v1 (detached)
#   bash ops/bc_lookahead/bc_lookahead.sh pick2 A,B,C,D round 2: the top 4 of round 1, 40 episodes each (detached)
#   bash ops/bc_lookahead/bc_lookahead.sh evalbest NAME  (Aditya 12/26: no round 2) wait for round 1 to finish, then run the
#                                                       recorded final-suite eval (model_eval.sh) on round 1's pick
#                                                       (RUN/picked/gap_scorer.json), detached; log ~/evalbest_NAME.log
#   bash ops/bc_lookahead/bc_lookahead.sh status
# IL_GROUPS=... (not GROUPS: bash keeps that name for the user's group ids) overrides the input groups (e.g. without lookahead for the control model). Nothing is deleted. The planner keeps DynamicGap's behaviour; only the scorer gains 6 input features
# (models trained before still load).
set -u
C=il_aditya; DG=/root/arena_ws/src/planners/dynamic_gap; RUN=${RUN:-mgs1222_nodg_la_s5_seed0}
M=/root/il_data/models/$RUN; E=/root/il_data/evals
ex() { docker exec $C bash -ic "$1" 2>&1 | grep -vE "job control|group ID"; }
case "${1:-}" in
build)
  ex "cd $DG && git status --short | head -5; echo branch: \$(git branch --show-current) \$(git log -1 --format=%h)
      git fetch -q https://github.com/am-2003/DynamicGap.git bc_lookahead && git log -1 --format='fetched %h %s' FETCH_HEAD
      git checkout -q -b shadow_lookahead 2>/dev/null || git checkout -q shadow_lookahead
      git -c user.name=am-2003 -c user.email=am-2003@users.noreply.github.com cherry-pick -X theirs 49a84a8e 2>&1 | tail -1
      git log --oneline -2
      cd /root/arena_ws && catkin build dynamic_gap 2>&1 | tail -3
      cd $DG/il_tools && python3 -m pytest -q test/test_il_model.py -k GapLookahead 2>&1 | tail -1" ;;
dataset)
  ex "test -e /root/il_data/datasets/mgs_final9_1226 && { echo exists: /root/il_data/datasets/mgs_final9_1226; exit 1; }
      S=\$(ls -d /root/il_data/mgs_final9_*/il_gap_selection/dgap_* 2>/dev/null); echo \"\$S\" | sed 's#.*/mgs_final9_#  mgs_final9_#'
      cd $DG/il_tools && ./il_build_dataset --out /root/il_data/datasets/mgs_final9_1226 \$S 2>&1 | tail -12" ;;
train)
  DATA=${2:-}
  [ -z "$DATA" ] && { echo "datasets on this PC:"; ex "ls -d /root/il_data/datasets/* 2>/dev/null | tail -20"; echo "pick one: bash ops/bc_lookahead/bc_lookahead.sh train /root/il_data/datasets/<name>"; exit 1; }
  ex "test -e $M && { echo $M exists; exit 1; }; mkdir -p /root/il_data/models
      cd $DG/il_tools && nohup ./il_train --data $DATA --out $M --groups ${IL_GROUPS:-edges,gvel,robot_vel,goal,waypoint,lookahead} \
         --save_every 5 --epochs 100 --patience 1000 --seed 0 > /root/il_data/models/${RUN}_train.log 2>&1 &
      sleep 20; tail -3 /root/il_data/models/${RUN}_train.log; echo started: $M" ;;
pick1)
  ex "cd $DG/il_tools && nohup ./il_pick_ckpt --run $M --suite il_select_v1.yaml --out $E/${RUN}_pick > $E/${RUN}_pick.log 2>&1 &
      sleep 30; tail -3 $E/${RUN}_pick.log" ;;
pick2)
  [ -z "${2:-}" ] && { echo "give the top 4 of round 1, e.g. ep0035,ep0050,ep0060,valbest"; exit 1; }
  ex "cd $DG/il_tools && nohup ./il_pick_ckpt --run $M --suite il_select_v1_x10.yaml --only $2 --out $E/${RUN}_pick_r2 > $E/${RUN}_pick_r2.log 2>&1 &
      sleep 30; tail -3 $E/${RUN}_pick_r2.log" ;;
evalbest)
  NAME=${2:?name for the eval, e.g. la_mgs1222}
  nohup bash -c "until docker exec $C test -f $M/picked/pick.json && ! docker exec $C pgrep -f '[i]l_pick_ckpt' >/dev/null; do sleep 120; done
     docker exec $C cat $M/picked/pick.json; sleep 20
     bash ops/bc_lookahead/model_eval.sh $NAME $M/picked/gap_scorer.json" > ~/evalbest_$NAME.log 2>&1 < /dev/null &
  echo "waiting for round 1 of $RUN, then the recorded eval '$NAME' starts by itself. log: ~/evalbest_$NAME.log" ;;
status)
  ex "tail -2 /root/il_data/models/${RUN}_train.log 2>/dev/null; ls $M/ckpts 2>/dev/null | tail -3
      for f in $E/${RUN}_pick.log $E/${RUN}_pick_r2.log; do [ -f \$f ] && { echo == \$f; tail -4 \$f; }; done
      for s in $E/${RUN}_pick/summary.csv $E/${RUN}_pick_r2/summary.csv; do [ -f \$s ] && { echo == \$s; column -s, -t < \$s | head -25; }; done
      ls $M/picked 2>/dev/null && cat $M/picked/pick.json 2>/dev/null" ;;
*) sed -n 2,12p "$0" ;;
esac
