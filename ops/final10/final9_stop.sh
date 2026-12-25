#!/bin/bash
# Stop this PC's final9 run (gc or ps) without touching its data. Host.
docker exec il_aditya bash -c 'pkill -f "final9[a-z]*_[r]un.sh"; pkill -f "labels_[k]eeper"; pkill -INT -f "[x]11grab"; pkill -f "bin/[r]oslaunch"; sleep 8; pkill -9 -f "[r]osmaster|[g]zserver|[m]ove_base|[p]edsim|[r]ecord_view"; sleep 2; pgrep -af "[r]oslaunch|[g]zserver" || echo ALL CLEAR'
pkill -f "final9[a-z]*_[w]atchdog"; echo "stopped (data kept)"
