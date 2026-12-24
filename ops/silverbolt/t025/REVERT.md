# T025 (silverbolt): how to revert the LOCAL changes

Nothing below deletes anything. The changed files and the local branch stay available.
Run it only when nothing is running in `il_aditya` (`pgrep -af "roslaunch|rosmaster|il_eval"` prints nothing).

## 1. Global costmap file (arena-simulation-setup, `imitation_learning` @ fc62229)

Backups next to the file:
- `.bak_nodyn` is the original: empty, md5 `d41d8cd98f00b204e9800998ecf8427e`, same as git HEAD.
- `.t025_two_lines_only` has the two ac375646 lines only, as used in attempt 1.

```bash
docker exec il_aditya bash -c '
cd /root/arena_ws/src/arena/simulation-setup/entities/robots/rto/configs/costmaps &&
cp -p global_costmap_params.yaml global_costmap_params.yaml.t025_nodyn_final &&
cp -p global_costmap_params.yaml.bak_nodyn global_costmap_params.yaml &&
md5sum global_costmap_params.yaml &&
cd /root/arena_ws/src/arena/simulation-setup && git status --short entities/robots/rto/configs/costmaps/'
```
- Expected md5: `d41d8cd98f00b204e9800998ecf8427e`.
- `git status` then lists only the untracked backup files.
- No rebuild is needed: it is a yaml file loaded at launch.

## 2. dynamic_gap back to `mgs_bc`, then rebuild

The local branch `shadow_labels_local` has two local commits on top of 4734b48:
- f6c1553: the shadow scorer and the purple global plan.
- 79e2f2c: il_score_labels and the arena.rviz displays.

The branch is never pushed. Keep it; just switch away from it.

```bash
docker exec il_aditya bash -c '
cd /root/arena_ws/src/planners/dynamic_gap && git status --short && git checkout mgs_bc &&
git log --oneline -1 && git status --short'
docker exec il_aditya bash -ic 'cd /root/arena_ws && catkin build dynamic_gap'
```
- Expected: `4734b48 il_pick_ckpt: --min-valid ...` with a clean tree.
- `il_tools/il_score_labels` and its test exist only on the local branch, so they disappear from the working tree when you switch.
- Check the rebuilt library: `grep -c "learned gap scorer SHADOW" /root/arena_ws/devel/.private/dynamic_gap/lib/libdynamic_gap.so` should print `0`.

## 3. Other files T025 added (harmless; leave them or move them into `_discarded/`)

- Suite: `arena-rosnav/arena_bringup/configs/benchmark/suites/ewan_daniel_v7v11_nodyn_rec.yaml` (untracked).
- Scripts in `/root/il_data/tools/`:
  - `t025_run.sh`
  - `t025_supervise.py`
  - `make_clips_t025.py`
  - `score_t038.py`
- Data:
  - `/root/il_data/ewan_nodyn_rec/`
  - `/root/il_data/_discarded/t025_attempt1_*`
- `Xvfb :95`, which T025 started in the container. Stop it with `pkill -f "Xvfb :95"` when no recording is running.
