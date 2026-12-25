# T001: set up il_aditya on mirage and show the final9gc suite on the desktop
Status: done
When: 2026-12-25 14:42–14:52 EST on mirage

**Summary:** `il_aditya` is set up with silverbolt's DynamicGap files, and the 9-stage suite is playing in RViz on mirage's desktop (`:0`), with the
softmax labels and the purple plan. The first start failed because the planner process crashed (the known MBF segfault), so I restarted it once.
**The suite is short: 1 episode per stage, about 1 min each, so roughly 9–10 min from 14:48:35.** To watch it again, use the command below.

## Commands (mirage host)
Stop:
```
docker exec il_aditya pkill -f "bin/[r]oslaunch"
```
Play it again. This stops anything left first, including the labels keeper, which never exits by itself in this script. Without that, a second one would run alongside it:
```
docker exec il_aditya bash -c 'pkill -f "bin/[r]oslaunch"; pkill -f "[f]inal10_labels_keeper.sh"; pkill -f "[i]l_score_labels"'; sleep 15
docker exec -d il_aditya bash /root/share/final10/final9gc_watch_mirage.sh
```
Check it (is the planner alive, is the robot moving, which stage):
```
docker exec il_aditya bash /root/share/t001/check.sh
```
**If the robot sits still with no plan or labels, the planner has crashed** (`mbf GONE` in the check). Nothing restarts it, so play it again.

## Done
1. `il` was idle (no roslaunch, gzserver or rosmaster), checked again before each start. I changed nothing in the other two containers and left the old `gz sim` processes alone.
2. Created `il_aditya` as in T000 plan step 3, plus `~/aditya_il_share` and `~/aditya_il_data`.
3. Kit: all 11 files match `kit.md5`. Installed, with `.bak_mirage` copies of the 4 files replaced (`start_trials_t041_shadow.launch` is new).
   - dynamic_gap: new local branch `mirage_shadow`, commit `a3f7da7` by `mirage-local`, not pushed. It is identical to the kit tree, with no leftover files.
   - The kit's head is `79e2f2c` on `shadow_labels_local`, with a clean status.
4. `catkin build pedsim_ros dynamic_gap`: **all 21 packages succeeded**, 0 failed, 22.8 s. `test_il_score_labels.py`: 7 of 7 pass.
5. Built the goal-clear stages: ended with `GC INSTALLED`. All 9 stage files in the scenarios folder match the built ones.
6. Ran `xhost +local:root` on `:0` and started the run. See Problems for the restart.

## Results
### Installed files (md5)
| file | md5 | as expected |
|---|---|---|
| ped_agent.cpp | 248032250af5 | yes |
| constants.py (VMAX 0.25) | c8f19943cd6d | yes |
| dgap_local_planner_params.yaml | bc08c24cb7ca | yes |
| rto global_costmap_params.yaml | 1a4b11d6ecec | yes |
| start_trials_t041_shadow.launch | dc023a0eac3f | yes |
| record_view.sh | 7740cbeca83a | yes |
| model gap_scorer.json / model.pt | ba43bd2e3d98 / 4bf39aa16e26 | yes |
| model history.csv / result.json | f3b1752af9d5 / bd430228294f | yes |

### Parity
- **VMAX 0.25 | ped_agent 248032250af5 | costmap 1a4b11d6ecec | projection_operator false**: all four as expected. The running sim also reports `/ped_vmax` 0.25 and projection_operator false.
- Compared with `ops/silverbolt/parity_mgs1222.txt` (12/22, before silverbolt's costmap and shadow-label changes), only these differ:
  the costmap file, the dynamic_gap branch and commit, and the model `aditya_ewan_hg_iwr_r14_seed0`, which is not on mirage and not needed here.
- `/root/.bashrc_il` exists in the image, so there is no gap there. Full output: `ops/mirage/parity.txt`.

### Goal-clear stages (peds whose path passes < 3 m from the goal)
| stage | before | after | closest path after (m) |
|---|---|---|---|
| dean_clusters …w062_g1 | 9 | **0** | 3.05 |
| dean_clusters …m1_w062_g1 | 9 | **0** | 3.05 |
| 10_boxedin_bc4v3bc8_s3 | 20 | **0** | 3.01 |
| 9_pinned_v4bc7_s3 | 16 | **0** | 3.03 |
| 5_nwstream_v11_f1 | 1 | **0** | 3.54 |
| 8_crossstream_v4bc7_s3 | 14 | **0** | 3.06 |
| 2_midcross_v6_s3 | 2 | **0** | 3.74 |
| 10_boxedin_bc4v3bc8_m1_s3 | 20 | **0** | 3.01 |
| 9_pinned_v4bc7_m1_s5 | 5 | **0** | 3.02 |

Spawns < 3 m are 0 for all 9, before and after. Full output: `ops/mirage/gc_build.txt`.

### The run
- Data: `~/aditya_il_data/final9gc_watch_1225_1348/`, launch log `final9gc_watch_1225_1348_launch.log` beside it. Container clocks are 1 h behind EST.
- **RTF about 0.45 while driving** (13.2 sim s in 29.5 s wall, including one stage change), so it plays at a bit under half speed.
  RViz uses about 3 cores for software rendering and showed 9 fps while driving.
- RViz window images: `~/aditya_il_share/t001/rviz_attempt2.png` and `rviz_attempt2b.png`. I viewed the first: it shows labels, purple plan and pedestrians.
- Last check: 14:52, planner alive, robot moving on **stage 3 of 9** (boxedin s3), stages 1 and 2 finished. I did not watch stages 4–9.

## Problems / needs
- **First start (14:44:30) failed: `mbf_costmap_nav` segfaulted at 14:44:59**, just after its first goal, and the robot never moved.
  - Kernel log: `mbf_costmap_nav[2467223]: segfault at 0 ... in libmbf_costmap_server.so`. Launch log: `[rto/move_base_flex-5] process has died [... exit code -11`.
  - jazz has the same kind of MBF segfault often (jazz T031), though the one quoted there is in `libmbf_abstract_server.so`. I did not find the root cause.
  - I stopped that run and moved its data to `~/aditya_il_data/_discarded/`. **It can happen again**, and the watch script has no watchdog.
- **Harmless messages:**
  - `final10v3_mirage.yaml: No such file`, from the s5 build script. That suite is not used here, and the pinned_m1_s5 stage it builds was installed.
  - The tracebacks and "master has died" early in the launch log come from the benchmark's normal relaunch. rviz, flatland_server and mbf also log crashes in the kernel log at that moment.
- **X access:** `:0` now accepts local root programs until logout. To close it: `DISPLAY=:0 xhost -local:root`.
- For viewing only: don't pool these episodes with jazz or silverbolt.
