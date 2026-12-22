# T020: bring silverbolt to jazz's settings for the MGS 1222 models (git, build, non-compliant peds)

Context (Aditya): jazz is training two new BC models on MGS demos (jazz T031). Silverbolt will pick the nodg model's
checkpoint and run part of the final eval, so its sim must match jazz exactly: ped speed 0.25, projection_operator false,
non-compliant pedestrians (Abdel's method, jazz T029), DynamicGap on branch `mgs_bc` (has upstream ivaROS
`imitation_learning` incl. Sabiq's RViz visible-peds change). Aditya authorised the code changes below. Start no sim.

1. Check nothing is running (rule 2). If something is, stop and report.
2. **DynamicGap to mgs_bc.** In the container, `/root/arena_ws/src/planners/dynamic_gap`: report `git status --short`, branch, commit.
   Keep any local changes with `git stash push -u -m "pre-mgs_bc 2026-12-22"` (report what was stashed), then
   `git fetch https://github.com/am-2003/DynamicGap mgs_bc && git checkout -B mgs_bc FETCH_HEAD` (expect c2e7ace), and
   `cd /root/arena_ws && catkin build dynamic_gap`. Confirm `.private/dynamic_gap/lib/libdynamic_gap.so` is newer than every file in src/ include/.
   Also confirm `git merge-base --is-ancestor <ivaROS imitation_learning head> HEAD` (fetch https://github.com/ivaROS/DynamicGap imitation_learning).
3. **Non-compliant peds (same as jazz).** Read `ops/jazz/NONCOMPLIANCE.md` and `ops/jazz/t029/t029_abdel_noncompliant.patch`.
   In `/root/arena_ws/src/arena/utils/pedsim_ros`: check branch/commit (jazz: global_path_custom_ped 8459005) and that
   `pedsim_engine/3rdparty/libpedsim/src/ped_agent.cpp` has md5 `5e4a81bf5e6e094af3897ffdfbb7d736` (jazz's original).
   If both match: `cp -p ped_agent.cpp ped_agent.cpp.bak_t020`, apply the patch (`git apply` or `patch -p1`), confirm md5
   `248032250af5ebd4c1bebdd48984a58a`, then `cd /root/arena_ws && catkin build pedsim_ros`. If the commit or md5 differ, do not
   patch: report the diff of that function against the patch.
   Also check `pedsim_simulator/src/element/agent.cpp` md5 is `ad7ea8fc92baa88d73094a4d862e4ca8` (unchanged original) and report.
4. **Other settings.** Confirm (report the lines): `VMAX = lp("VMAX", 0.25)` in arena-rosnav task_generator constants.py;
   `projection_operator: false` in simulation-setup `configs/mbf/local/dgap_local_planner_params.yaml`;
   suite `il_eval_heldout_v2.yaml` present in `arena_bringup/configs/benchmark/suites/` (list its stages) and every scenario it uses exists.
5. Fingerprint: run `ops/parity_check.sh` in the container (`docker exec -i il_aditya bash -s < ops/parity_check.sh > ops/silverbolt/parity_mgs1222.txt`).
   If `ops/jazz/parity_mgs1222.txt` is in this clone after a `git pull`, diff the two and list every difference (expected: host/date lines only).

Report each step. Delete nothing.
