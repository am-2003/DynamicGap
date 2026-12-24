# T041 revert (jazz, container il_aditya)

All T041 changes are local to the container. Nothing was pushed. Nothing is deleted below: retired files are moved into `_discarded/`.

```bash
docker exec -it il_aditya bash -i

# 1. global costmap file (simulation-setup, branch imitation_learning @ fc62229; the file is tracked, and HEAD's version is empty)
#    Current file (T042, 2026-12-24): silverbolt T025 attempt-2 file = ac375646's two lines + 41b5849's
#    obstacle_layer {enabled: false} and semantic_layer {observation_sources: ""}, md5 1a4b11d6ecec184e78352b699212bb76.
#    Backups beside it: .bak_nodyn (original, empty, d41d8cd9...), .t041_two_lines_only (T041 two lines, ffd4f7e3...).
cd /root/arena_ws/src/arena/simulation-setup/entities/robots/rto/configs/costmaps
mkdir -p _discarded && mv global_costmap_params.yaml _discarded/global_costmap_params.yaml.t042_41b5849
mv global_costmap_params.yaml.t041_two_lines_only _discarded/
mv global_costmap_params.yaml.bak_nodyn global_costmap_params.yaml   # the original empty file (md5 d41d8cd9...)
git -C /root/arena_ws/src/arena/simulation-setup status --short entities/   # should show only ?? _discarded/

# 2. dynamic_gap back to mgs_bc (branch shadow_labels_local is kept: cfb4057 shadow + purple, 434611f score labels + rviz)
cd /root/arena_ws/src/planners/dynamic_gap
git status --short            # must be clean
git checkout mgs_bc           # 4734b48
cd /root/arena_ws && catkin build dynamic_gap

# 3. T041-only files in arena-rosnav (untracked, used only by T041)
cd /root/arena_ws/src/arena/arena-rosnav/arena_bringup
mkdir -p launch/_discarded configs/benchmark/suites/_discarded
mv launch/start_trials_t041_shadow.launch launch/_discarded/
mv configs/benchmark/suites/ewan_daniel_v2v6_nodyn_rec.yaml configs/benchmark/suites/_discarded/
```

## T043 additions (2026-12-24, jazz)
No code/config change beyond the T041/T042 state above. New untracked files only:
```bash
cd /root/arena_ws/src/arena/arena-rosnav/arena_bringup
mv configs/benchmark/suites/best_case_v5_all_nodyn_rec.yaml configs/benchmark/suites/_discarded/   # md5 c33374349ca8...
# host share helpers (harmless): ~/aditya_il_share/t043/{labels_keeper.sh,make_clips_t043.py}
```
