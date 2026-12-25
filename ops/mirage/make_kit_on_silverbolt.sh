#!/bin/bash
# Run on SILVERBOLT host, from ~/ops_dynamicgap. Packs the exact files mirage needs to match silverbolt's DynamicGap setup
# (patched pedsim agent, VMAX 0.25, projection operator off, static-map global costmap, shadow-labels dynamic_gap tree,
# t041 shadow launch, base BC model, record_view) into ops/mirage/kit/ and pushes it on the ops branch, moving mirage task T001 from hold to tasks so the mirage agent starts the setup. Read-only on silverbolt.
set -e
K=$HOME/il_share/mirage_kit_$(date +%H%M%S); mkdir -p $K
docker exec il_aditya bash -c "set -e; S=/root/arena_ws/src; SS=\$S/arena/simulation-setup; O=/root/share/$(basename $K)
cp \$S/arena/utils/pedsim_ros/pedsim_engine/3rdparty/libpedsim/src/ped_agent.cpp \$O/
cp \$S/arena/arena-rosnav/task_generator/task_generator/constants.py \$O/
cp \$SS/configs/mbf/local/dgap_local_planner_params.yaml \$O/
cp \$SS/entities/robots/rto/configs/costmaps/global_costmap_params.yaml \$O/
cp \$S/arena/arena-rosnav/arena_bringup/launch/start_trials_t041_shadow.launch \$O/
cp -r /root/il_data/models/aditya_ewan_r0_retrain_seed2 \$O/model_aditya_ewan_r0_retrain_seed2
for s in \$S/planners/dynamic_gap/il_tools/snapshot_envs/scripts/video_kept_v2/record_view.sh /root/il_data/t040_hard_silverbolt_rec/video/record_view.sh; do [ -f \$s ] && { cp \$s \$O/record_view.sh; break; }; done
cd \$S/planners/dynamic_gap && git log -1 --format='%H %s' > \$O/dynamic_gap_head.txt && git branch --show-current >> \$O/dynamic_gap_head.txt && git status --short > \$O/dynamic_gap_status.txt
tar czf \$O/dynamic_gap_tree.tgz --exclude=.git --exclude='*.pyc' -C \$S/planners dynamic_gap
cd \$O && md5sum ped_agent.cpp constants.py dgap_local_planner_params.yaml global_costmap_params.yaml start_trials_t041_shadow.launch model_aditya_ewan_r0_retrain_seed2/* record_view.sh dynamic_gap_tree.tgz > kit.md5 2>/dev/null; chmod -R a+rX \$O"
cd ~/ops_dynamicgap && git pull -q origin ops && mkdir -p ops/mirage/kit && cp -r $K/* ops/mirage/kit/ && du -sh ops/mirage/kit && cat ops/mirage/kit/kit.md5 | cut -c1-12,33- | head -20
[ -e ops/mirage/hold/T001_setup_and_watch_final9gc.md ] && git mv ops/mirage/hold/T001_setup_and_watch_final9gc.md ops/mirage/tasks/
git add ops/mirage/kit && git -c user.name=am-2003 -c user.email=am-2003@users.noreply.github.com commit -qm "mirage kit: silverbolt's DynamicGap setup files (pedsim patch, VMAX, projop, costmap, shadow dynamic_gap tree, t041 launch, base BC model)" && git push -q origin HEAD:ops && echo "KIT PUSHED (mirage T001 queued)"
