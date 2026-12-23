#!/bin/bash
# Short status of this PC for ops/<pc>/heartbeat.md (no Claude involved; read-only).
PC=${1:-$(hostname)}
CT=${CONTAINER:-il_aditya}
echo "# $PC heartbeat"
echo "$(date '+%F %T %Z')"
echo
echo '```'
uptime
df -h "$HOME" | tail -1
echo "container: $(docker ps --filter "name=^${CT}$" --format '{{.Status}}' 2>/dev/null || echo '?')"
if ! docker ps --format '{{.Names}}' 2>/dev/null | grep -qx "$CT"; then
    # native ROS PC (sunstreaker): no container
    p=$(pgrep -af "il_eval_campaign|il_eval_repeat|roslaunch" | grep -v pgrep | cut -c1-160 | head -6)
    echo "running: ${p:-nothing}"
    W=${OPS_WS:-$HOME/MGS_arena_has_issues/arena_ws}
    grep -n "VMAX = " $W/src/arena/arena-rosnav/task_generator/task_generator/constants.py 2>/dev/null | head -1
    for f in $(ls -t $HOME/il_data/ewan_replicate*/*.log 2>/dev/null | head -1); do echo "== $f"; tail -n 3 "$f" | cut -c1-200; done
    echo '```'
    exit 0
fi
docker exec "$CT" bash -c '
p=$(pgrep -af "il_eval_campaign|il_eval_repeat|run_il_dataset|roslaunch" | grep -v pgrep | cut -c1-160 | head -6)
echo "running: ${p:-nothing}"
for f in $(ls -t /root/share/evals/*.out 2>/dev/null | head -2); do echo "== $f"; tail -n 3 "$f" | cut -c1-200; done
for f in $(ls -t /root/share/evals/*/campaign_*/campaign.log /root/share/evals/campaign_*/campaign.log 2>/dev/null | head -2); do echo "== $f"; tail -n 6 "$f" | cut -c1-200; done
c=$(ls -t /root/share/evals/*/campaign_*/comparison.md /root/share/evals/campaign_*/comparison.md 2>/dev/null | head -1)
[ -n "$c" ] && { echo "== $c (pooled)"; grep -A4 "All stages pooled" "$c" | cut -c1-260; }
grep -n "VMAX = " /root/arena_ws/src/arena/arena-rosnav/task_generator/task_generator/constants.py | head -1
' 2>&1
echo '```'
