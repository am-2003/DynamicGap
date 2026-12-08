#!/usr/bin/env bash
# Start an eval campaign in the background inside a container (run on the host).
# It keeps running after you log out; results and logs land in the share folder.
#
# Usage: docker/run_campaign.sh CONTAINER PLAN_IN_CONTAINER [SHARD]
#   SHARD  K/N to split one plan across N PCs (1/2 here, 2/2 on the other); default 1/1
# Watch:  docker/run_campaign.sh CONTAINER status
set -euo pipefail
NAME=$1; PLAN=$2; SHARD=${3:-1/1}
if [ "$PLAN" = status ]; then
  docker exec "$NAME" bash -lc 'for f in /root/share/evals/campaign_*/campaign.log; do echo "== $f"; tail -n 5 "$f"; done
    pgrep -af "il_eval_campaign|il_eval_repeat" | grep -v pgrep | sed "s/^/running: /" || echo "nothing running"'
  exit 0
fi
if docker exec "$NAME" pgrep -f il_eval_repeat >/dev/null; then
  echo "an il_eval_repeat is already running in $NAME: one sim per container. Not starting another."; exit 1
fi
TAG=$(basename "$PLAN" .yaml)_${SHARD/\//of}
docker exec -d "$NAME" bash -lc "source /root/.bashrc; mkdir -p /root/share/evals
  il_eval_campaign '$PLAN' --shard $SHARD >> /root/share/evals/$TAG.out 2>&1"
echo "started $TAG in $NAME. Watch: docker/run_campaign.sh $NAME status   (or tail the .out in the share's evals/)"
