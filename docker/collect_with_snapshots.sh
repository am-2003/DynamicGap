#!/bin/bash
# Host-side (e.g. jazz): MGS data collection in the il_aditya container with the snapshot node
# (il_tools/il_snapshot) running in the background, then the new sessions and the snapshots are
# copied to the share and uploaded to OneDrive. Press 'p' in RViz (gap selection tool active) to
# save a snapshot; needs rviz_plugins patched with docker/patch_rviz_p_key.py.
#
# Usage: collect_with_snapshots.sh [suite] [operator]
#   suite     default il_bc_snapshot_v1.yaml        operator  default aditya_mahesh
# Env: CONTAINER (il_aditya), SHARE (~/aditya_il_share, mounted at /root/share), PED_VMAX (0.25),
#      RCLONE_CONF (~/aditya_rclone.conf), REMOTE (gtonedrive). Run `xhost +local:root` first.
SUITE=${1:-il_bc_snapshot_v1.yaml}
OPERATOR=${2:-aditya_mahesh}
CT=${CONTAINER:-il_aditya}
SHARE=${SHARE:-$HOME/aditya_il_share}
VMAX=${PED_VMAX:-0.25}
RC="rclone --config ${RCLONE_CONF:-$HOME/aditya_rclone.conf}"
REMOTE=${REMOTE:-gtonedrive}

docker exec "$CT" bash -c "mkdir -p /root/share/snapshots /root/share/sessions && touch /tmp/collect_start"
docker exec -d "$CT" bash -ic 'touch /tmp/snap_loop_on; while [ -f /tmp/snap_loop_on ]; do
  until rostopic list 2>/dev/null | grep -q /rto/odom; do sleep 2; [ -f /tmp/snap_loop_on ] || exit; done
  rosrun dynamic_gap il_snapshot __ns:=/rto _out_dir:=/root/share/snapshots >> /root/share/snapshots/node.log 2>&1
  sleep 3; done'
docker exec -it "$CT" bash -ic "IL_SUITE=$SUITE IL_LAUNCH_ARGS='ped_vmax:=$VMAX' ~/run_il_dataset.sh $OPERATOR"
docker exec "$CT" bash -c 'rm -f /tmp/snap_loop_on; pkill -f "il_snapshot __ns"; true'

NEW=$(docker exec "$CT" bash -c 'find /root/il_data/il_gap_selection -mindepth 1 -maxdepth 1 -type d -newer /tmp/collect_start -printf "%f\n"')
for s in $NEW; do
  docker exec "$CT" bash -c "cp -rn /root/il_data/il_gap_selection/$s /root/share/sessions/"
done
docker exec "$CT" chown -R "$(id -u):$(id -g)" /root/share/sessions /root/share/snapshots
for s in $NEW; do
  echo "== upload $s"
  $RC copy "$SHARE/sessions/$s" "$REMOTE:il_sessions_pedsim_vmax$VMAX/$s" -P
done
$RC copy "$SHARE/snapshots" "$REMOTE:il_snapshots_pedsim_vmax$VMAX" -P
echo "sessions this run: ${NEW:-none}"
ls -t "$SHARE"/snapshots/snap_*.json 2>/dev/null | grep -v '\.meta\.json' | head
