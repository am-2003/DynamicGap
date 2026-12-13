# T004: compare this PC with the training setup (read-only)

Reference: `ops/reference/training_sunstreaker_2026-11-28/` = commits (versions.yaml) and uncommitted
diffs of every repo on sunstreaker during a training collection session. On sunstreaker,
arena_bringup was a separate repo (main @ b0498853) with local edits; in this container it lives
inside arena-rosnav. Change nothing.

1. arena-rosnav commits: inside the container, in /root/arena_ws/src/arena/arena-rosnav, check whether
   training's commit ba06050a85f0d74d4d121857b9952a8bf34b3620 is known
   (`git cat-file -t ba06050a`; if not, `git fetch origin ba06050a85f0d74d4d121857b9952a8bf34b3620`
   is allowed, read-only for the work tree). If available: `git log --oneline ba06050a..HEAD` and
   `git diff --stat ba06050a HEAD`, then the full `git diff ba06050a HEAD` for every file under
   task_generator/, arena_bringup/launch/, utils/plugins/, and any .py/.cpp/.h/.launch/.yaml that is
   not a suite or a generated task_generator_*.yaml. Save to ops/silverbolt/diffs/training_vs_here_arena-rosnav.diff.
2. For each file in the reference *.diff files (skip suites/*.yaml, resume_*.lock, task_generator_*.yaml,
   *.bkup, rviz files, config.yaml/contests that only pick a suite), check line by line whether the
   training version's added lines ("+" lines) are present in this container's copy of that file and
   the removed lines ("-") absent. Paths: arena_bringup.diff paths are relative to
   arena-rosnav/arena_bringup/; arena-rosnav.diff to arena-rosnav/; simulation-setup.diff to
   simulation-setup/; dynamic_gap.diff to planners/dynamic_gap/.
3. Report a table: file | training change present here? (yes / no / partly) | what differs.
   Then list every runtime-relevant difference between training and this PC (code, launch, params,
   planner config, task generator, pedsim), each with one line on whether it could change the robot's
   or pedestrians' behaviour. Fix nothing.
