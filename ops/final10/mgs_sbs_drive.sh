#!/bin/bash
# Drive the 9 final environments yourself (MGS), 1 episode each, desktop screen-recorded, for the MGS vs DynamicGap side-by-side.
# One launch per environment (a 1-stage suite each), so the sim never has to change environment inside a launch (that hung, 12/27).
# The script does not trust roslaunch returning (the benchmark relaunches itself at startup): it watches the episode log and
# stops the sim as soon as your episode has ended (goal or 120 s timeout), then starts the next environment.
# Host, from ~/ops_dynamicgap, at the PC's desktop. Ctrl+C during an environment skips it. Afterwards: bash ops/final10/mgs_sbs_video.sh
PC=$(hostname -s); case $PC in jazz|mirage) SH=$HOME/aditya_il_share;; silverbolt) SH=$HOME/il_share;; esac
K=$SH/final10; cp ops/final10/*.sh ops/final10/*.py ops/final10/*.yaml $K/ 2>/dev/null; cp ops/jazz/ewan_analysis/score_t038.py $K/
C=il_aditya
stopsim() { docker exec $C bash -c 'pkill -INT -f "bin/[r]oslaunch"; sleep 4; pkill -9 -f "bin/[r]oslaunch|[r]osmaster|[g]zserver|[f]latland_server|[p]edsim|[m]ove_base|[t]ask_generator|il_session_recorder|__name:=[r]viz|/rviz/rviz"; sleep 2; true'; }
docker exec $C pgrep -f bin/roslaunch >/dev/null && { echo "a roslaunch is running: stop it first (bash ops/final10/final9_stop.sh)"; exit 1; }
bash ops/final10/final10_rw_build.sh | tail -1
python3 - $K <<'PY'
import sys, re
K = sys.argv[1]; t = open(K + "/final9_sbs_drive.yaml").read()
blocks = re.split(r"\n(?=- name: )", t.split("stages:\n", 1)[1])
for i, b in enumerate(blocks): open(f"{K}/final9_sbs_{i+1}.yaml", "w").write("stages:\n" + b.rstrip() + "\n")
print(len(blocks), "environments")
PY
docker exec $C bash -c "SC=/root/arena_ws/src/arena/simulation-setup/worlds/gru_learn/scenarios
for f in \$(grep -o 'file: .*' /root/share/final10/final9_sbs_drive.yaml | cut -d' ' -f2); do [ -e \$SC/\$f ] || cp /root/share/final10/\$f \$SC/; [ -e \$SC/\$f ] || { echo missing \$f; exit 1; }; done
cp /root/share/final10/final9_sbs_[0-9]*.yaml /root/arena_ws/src/arena/arena-rosnav/arena_bringup/configs/benchmark/suites/ && echo 'suites installed'" || exit 1
DISPLAY=:1 xhost +local:root >/dev/null 2>&1
R=/root/il_data/mgs_sbs_$(date +%m%d_%H%M); echo $R > $K/mgs_sbs_last.txt
docker exec $C mkdir -p $R/video
docker exec -d $C bash -c "bash /root/share/final10/mgs_record_desktop.sh $R/video > $R/video/record_view.log 2>&1"
SKIP=0; trap 'SKIP=1' INT
for i in $(seq 1 9); do
  N=$(grep -o 'name: .*' $K/final9_sbs_$i.yaml | cut -d' ' -f2); SKIP=0
  before=$(docker exec $C bash -c "ls -d $R/il_gap_selection/dgap_* 2>/dev/null | wc -l")
  echo; echo "===== environment $i/9: $N   (drive to the goal; Ctrl+C skips)"
  docker exec -d $C bash -ic "export DISPLAY=:1; roslaunch arena_bringup start_trials.launch man_gap:=true tm_modules:=benchmark benchmark_suite:=final9_sbs_$i.yaml ped_vmax:=0.25 record_il:=true il_data_root:=$R il_operator:=Aditya-mahesh > $R/launch_$i.log 2>&1"
  t0=$(date +%s); gone=0; state=starting
  while [ $SKIP = 0 ]; do
    sleep 2
    # the episode has ended once its session logs anything after its reset (the next begin), or the sim has shut itself down
    ended=$(docker exec $C bash -c "f=\$(ls -td $R/il_gap_selection/dgap_* 2>/dev/null | head -1); n=\$(ls -d $R/il_gap_selection/dgap_* 2>/dev/null | wc -l); [ \$n -gt $before ] && grep -q '^reset,' \$f/episodes.csv 2>/dev/null && echo started; [ \$n -gt $before ] && grep -q '^begin,1,' \$f/episodes.csv 2>/dev/null && echo ended")
    case "$ended" in *ended*) echo "episode ended"; break;; *started*) [ $state = starting ] && { echo "episode started"; state=driving; };; esac
    if docker exec $C pgrep -f "bin/[r]oslaunch" >/dev/null; then gone=0; else gone=$((gone+2)); fi
    [ $gone -ge 20 ] && [ $(( $(date +%s) - t0 )) -gt 40 ] && { echo "sim shut down"; break; }
    [ $(( $(date +%s) - t0 )) -gt 240 ] && { echo "no end after 240 s: moving on"; break; }
  done
  [ $SKIP = 1 ] && echo "skipped"
  sleep 2; stopsim
done
trap - INT
docker exec $C bash -c "touch $R/video/stop; for i in \$(seq 30); do [ -e $R/video/video_done ] && break; sleep 1; done; ls -la $R/video/screen.mkv | cut -c1-120; cat $R/il_gap_selection/dgap_*/episodes.csv 2>/dev/null | grep -c '^reset,' | sed 's/^/episodes recorded: /'"
echo "next: bash ops/final10/mgs_sbs_video.sh"
