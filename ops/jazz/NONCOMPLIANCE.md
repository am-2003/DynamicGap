# Pedsim non-compliance switch (jazz, T027, 2026-12-21)

**File:** `/root/arena_ws/src/arena/utils/pedsim_ros/pedsim_engine/pedsim_simulator/src/element/agent.cpp`
(container `il_aditya`, pedsim_ros repo at commit 8459005, no other local changes)

- Original md5: `ad7ea8fc92baa88d73094a4d862e4ca8` (backup `agent.cpp.bak_t027`, same directory, `cp -p`)
- Patched md5:  `927daf961f1f5e635503d6d522e17e0f`
- Patch: `/root/il_data/t027_noncompliant.patch`, copy in `ops/jazz/t027/t027_noncompliant.patch`

## What changed (only this, in `Agent::move()`)
- Lines 521-527 (new): a function-local `static const bool kNonCompliant`, read once from `getenv("PEDSIM_NONCOMPLIANT")`
  (true only if it is exactly `1`). It prints one ROS_WARN when on.
- Line 595: `if (SCENE.robot ...)` became `if (!kNonCompliant && SCENE.robot ...)`
- Line 600: `if (!robotAvoidanceApplied)` became `if (!kNonCompliant && !robotAvoidanceApplied)`

When on, pedestrians never call `applyExternalRobotAvoidance` (they ignore the robot).
When the variable is unset, behaviour is exactly the same as before.

Note: `start_trials.launch` sets `ROSCONSOLE_CONFIG_FILE=arena_bringup/params/benchmarking.conf` (`log4j.logger.ros=FATAL`),
so the ROS_WARN is hidden during trials. Check for the mode with
`tr '\0' '\n' < /proc/$(pgrep -f lib/pedsim_simulator/pedsim_simulator)/environ | grep PEDSIM_NONCOMPLIANT` instead.

## Turn on
Pass the variable to the exec that runs roslaunch. Child processes, including the benchmark_resume relaunch, inherit it:
```
docker exec -d -e PEDSIM_NONCOMPLIANT=1 il_aditya bash -ic 'roslaunch arena_bringup start_trials.launch ...'
```

## Switch back
(a) Normal/compliant pedestrians: launch without `-e PEDSIM_NONCOMPLIANT=1`. No rebuild needed.

(b) Full restore of the original code (in il_aditya):
```
cd /root/arena_ws/src/arena/utils/pedsim_ros/pedsim_engine/pedsim_simulator/src/element
cp -p agent.cpp.bak_t027 agent.cpp && md5sum agent.cpp   # expect ad7ea8fc92baa88d73094a4d862e4ca8
cd /root/arena_ws && catkin build pedsim_simulator
```
(Or `git checkout -- pedsim_engine/pedsim_simulator/src/element/agent.cpp` in the pedsim_ros repo; it was clean before the patch.)
