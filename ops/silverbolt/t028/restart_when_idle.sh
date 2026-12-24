#!/bin/bash
# T028: restart silverbolt's ops loop on the current ops/poll.sh, but only while the old loop is idle
# (its only child is the inter-cycle `sleep`, i.e. no task running), so no task is killed or duplicated.
# Usage: restart_when_idle.sh <old loop pid>   (run detached; logs to ~/ops_restart_t028.log)
OLD=${1:?old loop pid}
LOG=$HOME/ops_restart_t028.log
log() { echo "$(date '+%F %T') $*" >> "$LOG"; }
DEADLINE=$((SECONDS + 12 * 3600))
log "watcher started; old loop pid $OLD"
sleep 120   # let the old loop push the T028 report first
while kill -0 "$OLD" 2>/dev/null; do
    kids=$(pgrep -P "$OLD")
    if [ -n "$kids" ] && [ "$(echo "$kids" | wc -l)" -eq 1 ] \
       && [ "$(ps -o comm= -p "$kids")" = sleep ] \
       && [ "$(ps -o etimes= -p "$kids" | tr -d ' ')" -lt 480 ] \
       && ! pgrep -f "claude -p" >/dev/null; then
        log "old loop idle (sleep pid $kids); stopping it"
        kill "$OLD"; sleep 2; kill "$kids" 2>/dev/null
        break
    fi
    if [ $SECONDS -gt $DEADLINE ]; then log "old loop never idle within 12 h; giving up, nothing changed"; exit 1; fi
    sleep 20
done
sleep 2
if kill -0 "$OLD" 2>/dev/null; then log "old loop still alive; not starting a second one"; exit 1; fi
if pgrep -f "bash ops/poll.sh" >/dev/null; then log "a poll.sh loop is already running; not starting another"; exit 1; fi
cd "$HOME/ops_dynamicgap" || { log "no clone"; exit 1; }
setsid nohup bash ops/poll.sh silverbolt >> "$HOME/ops_poll_silverbolt.log" 2>&1 < /dev/null &
sleep 3
log "started new loop: $(pgrep -af 'bash ops/poll.sh silverbolt' | head -1)"
