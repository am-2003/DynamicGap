# T000: first look at mirage (read-only)
Status: done
When: 2026-12-24 18:38–18:45 EST on mirage

**Summary:** mirage is docker-based and already has the same il-arena image as silverbolt (`17336d383f83`). There is no `il_aditya` container.
The existing `il` container is a stock install and matches none of the jazz/silverbolt settings. A new `il_aditya` from the local image needs
**no sudo and no change to anyone's setup**. Two things need a person: the OneDrive login, and a decision about 4 old Gazebo processes.
The main risk is speed: the CPU is slow per core and there is no working GPU driver.

## Done
- Looked at the machine, docker, both containers and the host workspace. In the containers I used only `docker exec` reads, `docker top`, `docker inspect` and `docker logs`.
- Nothing was installed, started, stopped or edited. This report is the only file I wrote.

## Results

### 1. Machine
| item | value |
|---|---|
| host / user | `mirage` / `zzz`; groups include `sudo` and `docker` (sudo not used) |
| OS | Ubuntu 24.04.5, kernel 7.0.0-43, up 40 days |
| CPU / RAM | Xeon E5-2696 v4 @ 2.20 GHz, 88 threads / 125 GB (118 GB available); load about 1 |
| GPU | Quadro K600 on the `nouveau` driver. **No NVIDIA driver and no `nvidia-smi`**. The nvidia container toolkit is installed, but I expect `--gpus` to fail without a driver (not tried) |
| disk | `/` and `$HOME` are the same disk: 1.9 TB, 1.7 TB free |
| displays | `X0` = the desktop (`:0`, zzz logged in); `X1001` = a second X server that answers (probably NoMachine) |
| tools on the host | git yes; rclone at `~/bin/rclone`; **tmux and ffmpeg missing** (ffmpeg and Xvfb are in the image) |

`poll.sh` is running without tmux (pid 1210133), so it will not survive a reboot.

### 2. Docker
Works without sudo (Docker 29.9.3).

| container | image | created / started | mounts |
|---|---|---|---|
| `il` | `ghcr.io/ivaros/il-arena:latest` (17336d383f83) | 2026-12-10, up 13 days | X11 socket; volume `il_sessions` → `/root/il_data/il_gap_selection` |
| `arena-arena_ws-arena-1` | `3d04c873499e` (created as `arena:arena-arena_ws`; that tag now points to a newer image, 6afa02619886) | 2026-08-27, up since 2026-11-14 | `~/arena_ws/*`, `/var/run/docker.sock`, X11; host network |

- **`il`**: ROS noetic, Ubuntu 20.04, `/root/arena_ws`. dynamic_gap is on `imitation_learning` and clean:
  - `1c5bf86` Merge PR #22 (2026-11-11)
  - `03bb419` il_check_session: replay selection with the planner's recorded bearing
  - `d700c2f` Merge PR #21
- `il:/root/il_data` (1.1 GB) holds `datasets`, `evals`, `il_gap_selection` and `models`, including an `anthony_v1` dataset, model and eval from 2026-12-10.
- **`arena-arena_ws-arena-1`**: ROS 2 jazzy, the newer Arena with `gz sim`. Not usable for our suite.

### 3. Native ROS
- No `/opt/ros` on the host. The only workspace I found is `~/arena_ws` (24 GB, owner zzz), the ROS 2 workspace mounted into the arena container.
  - Repo `ivaROS/Arena` @ 2f9f160, last built 2026-11-14. It has a ROS 2 `dynamic_gap` build. It uses hunav; the only pedsim item my search found is a `pedsim.yaml` config.
- Homes: `labmin`, `vipteam`, `zzz`. The first two are not readable by zzz, so I have no sizes.

### 4. Settings compared with jazz/silverbolt
Only `il` is comparable.

| setting | wanted | `il` on mirage | match |
|---|---|---|---|
| image | 17336d383f83 (silverbolt T000) | 17336d383f83 | yes |
| arena-rosnav / evaluation / simulation-setup / pedsim_ros commits | b9a337ace / 0398900 / fc62229 / 8459005 | same | yes |
| `ped_agent.cpp` md5 | 248032250af5… | 5e4a81bf5e6e… (the unpatched original) | **no** |
| `Pedsim.VMAX` (constants.py:214) | 0.25 | 0.5 | **no** |
| `projection_operator` | false | true (yaml md5 9d7dd27d…) | **no** |
| rto `global_costmap_params.yaml` md5 | 1a4b11d6… | d41d8cd9… (empty file) | **no** |
| dynamic_gap | `shadow_labels_local` on mgs_bc 4734b48 | `imitation_learning` 1c5bf86 | **no** |
| `il_score_labels`, `start_trials_t041_shadow.launch` | present | absent | **no** |
| base BC `aditya_ewan_r0_retrain_seed2` (ba43bd2e…) | present | absent, by name and by md5 | **no** |
| `start_trials.launch` md5 | 8388569204… | 8388569204… | yes |
| scenarios v7–v11 md5 | silverbolt T025's values | same | yes |
| merged-suite scenarios (amended / col / canon / dean / fg3) | present | absent | **no** |

arena-rosnav, evaluation, simulation-setup, pedsim_ros and dynamic_gap in `il` have no local edits. A new container from the image should therefore start in this same stock state.

### 5. Who is using it now
- **`il`: idle.** Only its `bash` is running: no roslaunch, rosmaster or gzserver. The last file activity was 2026-12-10 22:58 container time (the `anthony_v1` eval).
- **`arena-arena_ws-arena-1`: 4 `gz sim` processes** (`empty.sdf`) and one sicnav planner have been running since 2026-11-14, at about 6.5% CPU per `gz sim`.
  They look like leftovers: I found no files newer than 2026-11-14 in the workspace's `src` or `data`. I left them alone.

### 6. Proposed plan (NOT run)
Host commands are marked H, commands inside `il_aditya` are marked C. **No step needs sudo or changes someone else's setup**, except the optional ones at the end.
`O` = `~/ops_dynamicgap/ops`, `S` = `/root/arena_ws/src`, `SS` = `$S/arena/simulation-setup`.

1. H: check again that nobody is simulating: `docker exec il pgrep -af "roslaunch|gzserver"`.
2. H: `mkdir -p ~/aditya_il_share ~/aditya_il_data`
3. H: create the container (no `--gpus`; software OpenGL; its own data folder, not the `il_sessions` volume):
   ```
   docker run -dit --name il_aditya -e DISPLAY=:0 -v /tmp/.X11-unix:/tmp/.X11-unix \
     -v ~/aditya_il_share:/root/share -v ~/aditya_il_data:/root/il_data ghcr.io/ivaros/il-arena:latest bash
   ```
   This hides any `/root/il_data` content baked into the image; our runs don't need it.
4. **Needs a person:** put a `gtonedrive` rclone config in `~/aditya_rclone.conf` (absent now). zzz is shared, so anyone on this account could use that login.
   Aditya should decide whether that is acceptable. The alternative is copying the files over by hand.
5. H: `cp -r $O/jazz/{t029,t041,t043,t045,t046} $O/jazz/ewan_analysis $O/silverbolt/t034 ~/aditya_il_share/`
6. H: fetch into `~/aditya_il_share/dl/` with `rclone copy`:
   - the costmap file `global_costmap_params_used.yaml`, from `gtonedrive:ewan_replicate_1222/nodyn_global_planner/silverbolt/` (`scripts/`)
   - the v5 suite and scenarios, from `gtonedrive:best_case_MGS_scenarios_1221_v5/`
   - `gtonedrive:canonical_summer_video/scenarios/`
   - `gtonedrive:amended_v6v11_1224/merged/`, once jazz T047 has uploaded it
   - **the base BC model folder**. I found no OneDrive path for it in the ops files, so jazz or silverbolt may have to upload it first.
7. C: pedestrians. In `$S/arena/utils/pedsim_ros/pedsim_engine/3rdparty/libpedsim/src`:
   `cp -p ped_agent.cpp ped_agent.cpp.bak_mirage && patch ped_agent.cpp < /root/share/t029/t029_abdel_noncompliant.patch`. Expect md5 248032250af5….
8. C: `sed -i 's/lp("VMAX", 0.5)/lp("VMAX", 0.25)/' $S/arena/arena-rosnav/task_generator/task_generator/constants.py`
9. C: `sed -i 's/projection_operator: true/projection_operator: false/' $SS/configs/mbf/local/dgap_local_planner_params.yaml`. Expect md5 bc08c24cb7….
10. C: back up the empty rto `global_costmap_params.yaml` as `.bak_nodyn`, then copy in the file from step 6. Expect md5 1a4b11d6….
11. C: dynamic_gap, in `$S/planners/dynamic_gap`:
    ```
    git fetch https://github.com/am-2003/DynamicGap.git mgs_bc     # head is 4734b48 today
    git checkout -b shadow_labels_local 4734b48
    git -c user.name=mirage-local -c user.email=mirage-local@localhost am /root/share/t041/shadow_labels_local.patch
    git apply /root/share/t041/score_labels/dynamic_gap.patch && chmod +x il_tools/il_score_labels
    ```
    Then set the `/rto/relevant_global_plan_snippet` MarkerArray to `Enabled: true` in `rviz/arena.rviz` and commit locally (never push).
    Expect md5: `Planner.cpp` 9cfb3dc8…, `TrajectoryVisualizer.cpp` 8d117ca5…, `il_score_labels` 766cd3c0…, `arena.rviz` 2c34bc42….
12. C: `cd /root/arena_ws && catkin build pedsim_ros dynamic_gap`, then `python3 $S/planners/dynamic_gap/il_tools/test/test_il_score_labels.py` (7 tests).
13. C: copy `t041/start_trials_t041_shadow.launch` (md5 dc023a0e…) into `arena_bringup/launch/`.
    Copy the model to `/root/il_data/models/aditya_ewan_r0_retrain_seed2/` (`gap_scorer.json` md5 ba43bd2e…).
14. C: install the merged suite and its scenarios with `cp -n` into `arena_bringup/configs/benchmark/suites/` and `$SS/worlds/gru_learn/scenarios/`. Compare md5s with the jazz T047 / silverbolt T037 lists.
15. H: `docker exec -i il_aditya bash -s < $O/parity_check.sh > $O/mirage/parity.txt`, then diff it against `$O/jazz/t043/parity.txt`.
16. H: `DISPLAY=:0 xhost +local:root`. This opens the shared desktop to local root processes until logout or `xhost -local:root`.
17. **Speed test before any counted run:** one stage, 1–2 episodes, launched as in `silverbolt/t035/t035_run.sh` with paths changed and `DISPLAY=:0`. Do the usual first-3-minute checks and record the RTF.
    Compare with silverbolt's 0.57–0.60 on 50-ped stages. If mirage is much slower, don't pool its results with the other PCs.
18. Run mirage's share of the suite, with the watchdog, labels keeper and scoring as in T046.

**Optional, not needed for the plan:**
- Install tmux and ffmpeg on the host: **needs sudo**.
- Install an NVIDIA driver: **needs sudo and a reboot, and affects everyone**. The K600 is an old card, so I don't recommend it.
- Stop the 4 old `gz sim` processes: **changes someone else's setup**; their owner has to agree.

## Problems / needs
- **OneDrive login and base BC model:** steps 4 and 6 above. These block the setup.
- **Old `gz sim` processes:** the mirage rule only says to check `il`, but these are technically someone's running sims. Aditya should say whether we may run alongside them.
  They use about a quarter of one core in total, and a bridge-network `il_aditya` would be separate from their ROS 2 network.
- **Speed is untested:** Gazebo-free flatland, RViz and the recording would all run on 2.2 GHz cores with software rendering. Step 17 measures it.
- `run_campaign.sh` is not on mirage. The suite runs above don't use it; campaigns would need a copy from jazz.
- `record_view.sh` is not in the stock image's dynamic_gap. If mgs_bc doesn't include it, there is a copy at `$O/jazz/export_kept_v2/scripts/video_kept_v2/record_view.sh`.
