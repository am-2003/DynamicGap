#!/bin/bash
# The ops loop on a lab PC: pull the ops branch, run each new task in ops/<pc>/tasks/ with
# Claude Code (headless), push the report, and push a heartbeat every few cycles.
# Usage (normally started by setup_pc.sh inside tmux session "ops"):  ops/poll.sh <pc>
# Env: OPS_INTERVAL seconds between pulls (600), OPS_HEARTBEAT_EVERY cycles per heartbeat (3),
#      OPS_TASK_TIMEOUT max seconds per task (10800), CLAUDE_BIN (claude).
# Stop: touch <clone>/STOP (checked every cycle), or pkill -f ops/poll.sh / tmux kill-session -t ops.
PC=${1:?usage: poll.sh <pc>}
cd "$(dirname "$(realpath "$0")")/.." || exit 1
INTERVAL=${OPS_INTERVAL:-600}
HB_EVERY=${OPS_HEARTBEAT_EVERY:-3}
TASK_TIMEOUT=${OPS_TASK_TIMEOUT:-10800}
CLAUDE=${CLAUDE_BIN:-claude}
mkdir -p "ops/$PC/done"

push() {  # commit what changed under ops/$PC and push (retry once after a rebase)
    git add "ops/$PC" && git commit -qm "$PC: $1" || return 0
    git push -q origin ops || { git pull -q --rebase origin ops && git push -q origin ops; }
}

n=0
while [ ! -f STOP ]; do
    if ! git pull -q --rebase origin ops; then
        echo "$(date '+%F %T') pull failed; retrying in 60 s"; sleep 60; continue
    fi
    for t in $(ls "ops/$PC/tasks/"T*.md 2>/dev/null | sort); do
        id=$(basename "$t" .md)
        report="ops/$PC/done/$id.md"
        [ -f "$report" ] && continue
        echo "$(date '+%F %T') running $id"
        prompt="$(cat ops/AGENT.md)

---
PC: $PC
Ops clone (your working directory): $(pwd)
Write your report to: $report
Task ($t):

$(cat "$t")"
        timeout "$TASK_TIMEOUT" "$CLAUDE" -p "$prompt" \
            --allowedTools "Bash,Read,Write,Edit,Glob,Grep" --max-turns 100 \
            > "ops/$PC/done/$id.log" 2>&1
        rc=$?
        [ -f "$report" ] || printf '# %s\nStatus: failed\nWhen: %s on %s\n\nThe agent exited (code %s) without writing a report; see %s.log.\n' \
            "$id" "$(date '+%F %T')" "$PC" "$rc" "$id" > "$report"
        tail -c 20000 "ops/$PC/done/$id.log" > "ops/$PC/done/$id.log.tmp" && mv "ops/$PC/done/$id.log.tmp" "ops/$PC/done/$id.log"
        push "$id done"
        echo "$(date '+%F %T') $id finished (exit $rc)"
    done
    if [ $((n % HB_EVERY)) -eq 0 ]; then
        bash ops/heartbeat.sh "$PC" > "ops/$PC/heartbeat.md" 2>&1
        push "heartbeat"
    fi
    n=$((n + 1))
    sleep "$INTERVAL"
done
echo "STOP file found; exiting"
