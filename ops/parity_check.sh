#!/bin/bash
# Read-only fingerprint of an arena workspace, to check that PCs run the same code and config.
# Prints one line per item; compare the outputs of all PCs line by line.
#   in the container:  docker exec il_aditya bash /root/share/parity_check.sh > ~/parity_$(hostname).txt
#   native (sunstreaker): bash parity_check.sh ~/MGS_arena_has_issues/arena_ws/src ~/il_data/models > ~/parity_$(hostname).txt
# Args: [workspace src dir (/root/arena_ws/src)] [models dir (/root/il_data/models)]
# Changes nothing.
W=${1:-/root/arena_ws/src}
M=${2:-/root/il_data/models}
h() { [ -f "$1" ] && md5sum "$1" | cut -c1-10 || echo "missing"; }
echo "host=$(hostname) ws=$W date=$(date '+%F %T')"

echo "## repos (branch, commit, uncommitted changes)"
for g in $(find "$W" -maxdepth 5 -name .git \( -type d -o -type f \) 2>/dev/null | sort); do
    d=$(dirname "$g"); n=${d#$W/}
    b=$(git -C "$d" rev-parse --abbrev-ref HEAD 2>/dev/null); c=$(git -C "$d" rev-parse --short=10 HEAD 2>/dev/null)
    echo "repo $n branch=$b commit=$c"
    git -C "$d" diff HEAD --name-only 2>/dev/null | while read -r f; do
        echo "  modified $n/$f diff=$(git -C "$d" diff HEAD -- "$f" | grep -E '^[-+][^-+]' | md5sum | cut -c1-10)"
    done
done

echo "## key settings"
TG=$(find "$W" -path "*task_generator/task_generator/constants.py" | head -1)
echo "ped_vmax: $(grep -m1 -E 'VMAX *= *lp' "$TG" | sed 's/^ *//')"
P=$(find "$W" -path "*configs/mbf/local/dgap_local_planner_params.yaml" | head -1)
echo "dgap_local_planner_params.yaml md5=$(h "$P")"
grep -nE "^\s*[A-Za-z_]+:\s*[-0-9.a-z]+" "$P" 2>/dev/null | sed 's/^/  dgap /' | head -80
SL=$(find "$W" -path "*arena_bringup/launch/start_trials.launch" | head -1)
echo "start_trials.launch md5=$(h "$SL")"
for f in $(find "$W" -path "*entities/robots/rto*" -name "*.yaml" 2>/dev/null | sort); do echo "robot ${f#$W/} md5=$(h "$f")"; done

echo "## eval suite and scenarios"
S=$(find "$W" -path "*benchmark/suites/il_eval_heldout_v2.yaml" | head -1)
echo "il_eval_heldout_v2.yaml md5=$(h "$S")"
for f in 0_50ped_middle_start_v3 0_50ped_middle_start_v7 0_50ped_middle_start_v10 smartgap_scenario5 smartgap_scenario7 smartgap_scenario11 \
         0_50ped_middle_start_v2 0_50ped_middle_start_v4 0_50ped_middle_start_v6 0_50ped_middle_start_v8 smartgap_scenario1 smartgap_scenario3 smartgap_scenario6 smartgap_scenario8; do
    hits=$(find "$W" -name "$f.json" -path "*scenarios*" 2>/dev/null | sort)
    if [ -z "$hits" ]; then echo "scenario $f.json missing"; fi
    for x in $hits; do echo "scenario ${x#$W/} md5=$(h "$x")"; done
done

echo "## models"
for m in aditya_ewan_r0_retrain_seed2 aditya_ewan_hg_iwr_r14_seed0; do
    if [ -d "$M/$m" ]; then
        echo "model $m md5=$(cd "$M/$m" && find . -type f ! -name '*.log' | sort | xargs md5sum | md5sum | cut -c1-10) files=$(find "$M/$m" -type f | wc -l)"
    else echo "model $m missing"; fi
done
echo "## python / ros"
echo "python $(python3 --version 2>&1)  ros ${ROS_DISTRO:-?}  torch $(python3 -c 'import torch;print(torch.__version__)' 2>/dev/null || echo none)"
