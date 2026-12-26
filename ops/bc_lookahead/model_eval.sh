#!/bin/bash
# Recorded closed-loop eval of a learned gap scorer on the final suite (9 stages, 113 eps on jazz / 112 on silverbolt).
# Host, from ~/ops_dynamicgap:  bash ops/bc_lookahead/model_eval.sh NAME /root/il_data/models/<run>/picked/gap_scorer.json
# The model drives (DynamicGap does not); same sim setup as the DynamicGap final-suite runs; screen + bags recorded.
# Data: /root/il_data/final9eval_<NAME>_<pc>_rec.  Progress / score: model_eval.sh NAME status | score
set -u
PC=$(hostname -s); case $PC in jazz|mirage) SH=$HOME/aditya_il_share;; silverbolt) SH=$HOME/il_share;; *) echo "run on jazz or silverbolt"; exit 1;; esac
NAME=${1:?name}; ARG=${2:?model path or status/score}; R=/root/il_data/final9eval_${NAME}_${PC}_rec
cd "$(dirname "$0")/../.."; K=$SH/final10; cp ops/final10/* $K/ 2>/dev/null; cp ops/bc_lookahead/*.sh $K/; cp ops/jazz/ewan_analysis/score_t038.py $K/
if [ "$ARG" = status ]; then
  docker exec il_aditya bash -c "n=\$(grep -c ',begin,' \$(ls -dS $R/il_gap_selection/dgap_*/episodes.csv | head -1) 2>/dev/null); echo episodes started: \$n; tail -2 ${R}_launch.log | cut -c1-150; ls $R/video/video_done 2>/dev/null && echo FINISHED"; exit 0; fi
if [ "$ARG" = score ]; then
  docker exec il_aditya bash -ic "cd /root/share/final10; O=eval_${NAME}_${PC}_\$(date +%H%M%S); for d in $R/il_gap_selection/dgap_*; do nice -n 19 python3 score_t038.py ev \$d \$O >/dev/null 2>&1; done; python3 -c \"
import csv, collections
R=list(csv.DictReader(open('\$O/episodes_ev.csv'))); S=collections.OrderedDict()
for r in R: S.setdefault(r['stage'], []).append(r)
for s, L in S.items(): print(s[:44].ljust(46), 'contact %2d/%2d' % (sum(int(r['contacts'])>0 for r in L), len(L)), 'goal %2d' % sum(r['result']=='GOAL' for r in L), 'min %.2f' % min(float(r['min_ped_m']) for r in L))
print('TOTAL $NAME $PC contact episodes: %d/%d, goal %d' % (sum(int(r['contacts'])>0 for r in R), len(R), sum(r['result']=='GOAL' for r in R)))
\"" 2>&1 | grep -vE "job control|group ID"; exit 0; fi
MODEL=$ARG
docker exec il_aditya test -f $MODEL || { echo "no model at $MODEL"; exit 1; }
docker exec il_aditya pgrep -f "bin/roslaunch" >/dev/null && { echo "a sim is running: stop it first (bash ops/final10/final9_stop.sh)"; exit 1; }
docker exec il_aditya test -e $R && { echo "$R exists (already run? use another NAME)"; exit 1; }
echo "== stages"; bash ops/final10/final10_rw_build.sh | tail -2
docker exec il_aditya bash -c "SC=/root/arena_ws/src/arena/simulation-setup/worlds/gru_learn/scenarios; SU=/root/arena_ws/src/arena/arena-rosnav/arena_bringup/configs/benchmark/suites; L=/root/arena_ws/src/arena/arena-rosnav/arena_bringup/launch
for f in \$(grep -o 'file: .*' /root/share/final10/final9eval_${PC}.yaml | cut -d' ' -f2); do cp /root/share/final10/\$f \$SC/ 2>/dev/null; cmp -s /root/share/final10/\$f \$SC/\$f || { echo \"PROBLEM \$f\"; exit 1; }; done
cp /root/share/final10/final9eval_${PC}.yaml \$SU/ && echo \"suite ok: \$(grep -c 'name:' \$SU/final9eval_${PC}.yaml) stages, \$(grep -o 'episodes: [0-9]*' \$SU/final9eval_${PC}.yaml | awk '{s+=\$2} END {print s}') episodes\"
# the shadow launch with the scorer DRIVING: shadow off, scorer path from the argument (not the hard-coded base BC)
sed -e 's#<param name=\"/learned_gap_scorer_shadow\" type=\"bool\" value=\"true\" />#<param name=\"/learned_gap_scorer_shadow\" type=\"bool\" value=\"false\" />#' \
    -e 's#<param name=\"/learned_gap_scorer_path\" type=\"str\" value=\"/root/il_data/models/aditya_ewan_r0_retrain_seed2/gap_scorer.json\" />#<!-- model eval: scorer path from the argument -->#' \
    \$L/start_trials_t041_shadow.launch > \$L/start_trials_t041_model.launch
grep -c 'learned_gap_scorer_shadow.*false' \$L/start_trials_t041_model.launch | sed 's/^/shadow off: /'; grep -c 'aditya_ewan_r0' \$L/start_trials_t041_model.launch | sed 's/^/hard-coded base path left (want 0): /'" || exit 1
echo "== setup check"
docker exec il_aditya bash -c 'S=/root/arena_ws/src; grep -n "lp(\"VMAX\"" $S/arena/arena-rosnav/task_generator/task_generator/constants.py | head -1
md5sum $(find $S -name ped_agent.cpp | head -1) $S/arena/simulation-setup/entities/robots/rto/configs/costmaps/global_costmap_params.yaml | cut -c1-12
grep -h "projection_operator" $S/arena/simulation-setup/configs/mbf/local/dgap_local_planner_params.yaml; git -C $S/planners/dynamic_gap branch --show-current'
echo "expect: VMAX 0.25 | 248032250af5 | 1a4b11d6ecec | projection_operator: false | shadow_lookahead (or shadow_labels_local for a model without lookahead)"
DISPLAY=:1 xhost +local:root >/dev/null 2>&1
docker exec -d il_aditya bash /root/share/final10/model_eval_run.sh $PC $NAME $MODEL
sed -e "s#final9ps_\${PC}_rec#final9eval_${NAME}_\${PC}_rec#g" ops/final10/final9ps_watchdog.sh > $K/model_eval_watchdog_$NAME.sh
setsid nohup bash $K/model_eval_watchdog_$NAME.sh $PC > $K/watchdog_eval_${NAME}_$PC.log 2>&1 < /dev/null &
echo "started $NAME (~2.5 h). progress: bash ops/bc_lookahead/model_eval.sh $NAME status   score: ... $NAME score"
