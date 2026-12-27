#!/bin/bash
# Drive the 9 final stages yourself (MGS), 1 episode each, screen-recorded for the MGS vs DynamicGap side-by-side video.
# Host, from ~/ops_dynamicgap, at the PC's desktop (RViz opens on :1). Same sim setup as the earlier MGS drives (final10_drive.sh).
# Each environment launches on its own and closes when its episode ends; then: bash ops/final10/mgs_sbs_video.sh
PC=$(hostname -s); case $PC in jazz|mirage) SH=$HOME/aditya_il_share;; silverbolt) SH=$HOME/il_share;; esac
K=$SH/final10; cp ops/final10/* $K/ 2>/dev/null; cp ops/jazz/ewan_analysis/score_t038.py $K/
docker exec il_aditya pgrep -f bin/roslaunch >/dev/null && { echo "a roslaunch is running: stop it first (bash ops/final10/final9_stop.sh)"; exit 1; }
bash ops/final10/final10_rw_build.sh | tail -1
# One launch per environment (a 1-stage, 1-episode suite each): the in-launch stage change hung after the first environment
# (12/27: episode ended at the goal, the next reset never finished). Each launch ends by itself when its episode ends.
docker exec il_aditya bash -c "SC=/root/arena_ws/src/arena/simulation-setup/worlds/gru_learn/scenarios
for f in \$(grep -o 'file: .*' /root/share/final10/final9_sbs_drive.yaml | cut -d' ' -f2); do [ -e \$SC/\$f ] || cp /root/share/final10/\$f \$SC/; [ -e \$SC/\$f ] || { echo missing \$f; exit 1; }; done; echo 'scenarios ok'" || exit 1
python3 - $K <<'PY'
import sys, re
K = sys.argv[1]; t = open(K + "/final9_sbs_drive.yaml").read()
blocks = re.split(r"\n(?=- name: )", t.split("stages:\n", 1)[1])
for i, b in enumerate(blocks):
    open(f"{K}/final9_sbs_{i+1}.yaml", "w").write("stages:\n" + b.rstrip() + "\n")
print(len(blocks), "one-stage suites")
PY
docker exec il_aditya bash -c "cp /root/share/final10/final9_sbs_[0-9]*.yaml /root/arena_ws/src/arena/arena-rosnav/arena_bringup/configs/benchmark/suites/"
DISPLAY=:1 xhost +local:root >/dev/null 2>&1
R=/root/il_data/mgs_sbs_$(date +%m%d_%H%M); echo $R > $K/mgs_sbs_last.txt
docker exec il_aditya mkdir -p $R/video
docker exec -d il_aditya bash -c "bash /root/share/final10/mgs_record_view.sh $R/video > $R/video/record_view.log 2>&1"
trap 'true' INT
for i in $(seq 1 9); do
  N=$(grep -o 'name: .*' $K/final9_sbs_$i.yaml | cut -d' ' -f2)
  echo; echo "===== environment $i/9: $N  (drive to the goal; the sim closes by itself when the episode ends; Ctrl+C skips it)"
  docker exec -it il_aditya bash -ic "export DISPLAY=:1; roslaunch arena_bringup start_trials.launch man_gap:=true tm_modules:=benchmark benchmark_suite:=final9_sbs_$i.yaml ped_vmax:=0.25 record_il:=true il_data_root:=$R il_operator:=Aditya-mahesh > /tmp/mgs_sbs_launch_$i.log 2>&1"
  docker exec il_aditya bash -c 'pkill -INT -f "bin/[r]oslaunch"; sleep 3; pkill -9 -f "[r]osmaster|[g]zserver|[f]latland_server|[p]edsim|[m]ove_base"; true'
  [ $i -lt 9 ] && { read -t 8 -p "next environment in 8 s (q + Enter to stop here) " a; [ "$a" = q ] && break; }
done
docker exec il_aditya bash -c "touch $R/video/stop; for i in \$(seq 30); do [ -e $R/video/video_done ] && break; sleep 1; done; ls -la $R/video/screen.mkv; cat $R/il_gap_selection/dgap_*/episodes.csv 2>/dev/null | grep -c '^reset,' | sed 's/^/episodes recorded: /'"
echo "next: bash ops/final10/mgs_sbs_video.sh"
