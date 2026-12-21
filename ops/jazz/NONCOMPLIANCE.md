# Pedsim non-compliance (jazz, il_aditya). Current method: Abdel's (T029, 2026-12-21)

Pedestrians are **non-compliant by default in every run**. No flag or env var is needed.
pedsim_ros repo: `/root/arena_ws/src/arena/utils/pedsim_ros` (commit 8459005). After T029, its only change is the one line below.

## Current change (T029): libpedsim robot-strength fallback 0.3 -> 0.0
File: `pedsim_engine/3rdparty/libpedsim/src/ped_agent.cpp`, line 557, in `Tagent::applyExternalRobotAvoidance()`
```
-      (forceFactorRobot > 0.0) ? forceFactorRobot : 0.3;
+      (forceFactorRobot > 0.0) ? forceFactorRobot : 0.0;
```
- Original md5 `5e4a81bf5e6e094af3897ffdfbb7d736` (backup `ped_agent.cpp.bak_t029`, same dir, `cp -p`)
- Patched md5  `248032250af5ebd4c1bebdd48984a58a`
- Patch: `/root/il_data/t029_abdel_noncompliant.patch`, copy in `ops/jazz/t029/t029_abdel_noncompliant.patch`
- Built with `catkin build pedsim_ros` (all 10 packages).

Why it works: our launches send `force_factor_robot` 0 (T026: constants.py fallback, pedsim.yaml not loaded), so
`robotStrength` = 0 and the sideways dodge `robotLateral = robotStrength * side * (0.65 + 1.2*prox)` is 0.
Check in a running sim: `rostopic echo -n 1 /pedsim_simulator/simulated_agents | grep robot_ffactor` shows 0.0.
If a scenario ever sets force_factor_robot > 0, that value is used and peds dodge again.

### What still reacts to the robot (by code reading, not removed by Abdel's change)
The bypass `applyExternalRobotAvoidance` still runs. Agent.cpp calls it for any robot within 6 m (7 m once engaged) inside
±100° of the ped's heading. When it runs, it replaces the normal `Tagent::move()` for that tick:
1. **Slowdown:** `speedScale = 1 - 0.25*proximity`, where proximity = (6 - d)/6. Speed is 0.90*vmax at 6 m and
   ~0.68*vmax at contact (up to 25% slower).
2. **Different steering:** turn rate 1.40 rad/s instead of 1.0. The ped-ped/wall lateral avoidance is used unsmoothed
   (×0.22, clamp ±0.45, no deadband) instead of move()'s smoothed ×0.40/±0.85. No robot term.
3. **Ped-ped slowdowns are skipped** (move()'s triggers A/B for head-on and following), so near the robot peds may walk
   faster than they would otherwise when close to other peds.
4. A ped idle because A* found no path (`pathFailIdle_`) starts walking again and replans when the bypass engages.
The social force ignores robots (`ped_agent.cpp:226-227`), and `robot_force` is 0 for all agents.
To also remove 1-4, you would need the T027-style skip of the bypass call (not applied now).

## Previous method (T027, reverted in T029)
T027 gated the bypass call in `pedsim_simulator/src/element/agent.cpp` on env var `PEDSIM_NONCOMPLIANT=1`
(patched md5 `927daf961f1f5e635503d6d522e17e0f`, patch `ops/jazz/t027/t027_noncompliant.patch`).
T029 restored it: `cp -p agent.cpp.bak_t027 agent.cpp`, md5 `ad7ea8fc92baa88d73094a4d862e4ca8` (original).
The env var does nothing now.
Caveat: `cp -p` keeps the old mtime, so catkin will not recompile a file restored this way. T029 had to `touch agent.cpp`
(content unchanged) before rebuilding. Do the same after any `cp -p` restore.

## Switch back to compliant pedestrians (in il_aditya, with no sim running)
```
cd /root/arena_ws/src/arena/utils/pedsim_ros/pedsim_engine/3rdparty/libpedsim/src
cp -p ped_agent.cpp.bak_t029 ped_agent.cpp && touch ped_agent.cpp && md5sum ped_agent.cpp   # expect 5e4a81bf5e6e094af3897ffdfbb7d736
cd /root/arena_ws && catkin build pedsim_ros
```
(Or `git checkout -- pedsim_engine/3rdparty/libpedsim/src/ped_agent.cpp` in the pedsim_ros repo, then the same build.)
Back to non-compliant: `cp ped_agent.cpp ped_agent.cpp.bak_t029_compliant` if wanted, then re-apply the patch
(`patch -p0 < /root/il_data/t029_abdel_noncompliant.patch` from the src dir, or edit line 557), then `catkin build pedsim_ros`.
