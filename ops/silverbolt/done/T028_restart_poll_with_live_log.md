# T028: restart this PC's agent loop on the current ops/poll.sh
Status: done (restart scheduled; it runs once the old loop is idle, i.e. after T029 and T030)
When: 2026-12-24 12:00 EST on silverbolt

## Done
- The running loop is PID 52320, `bash ops/poll.sh silverbolt`. It was started at 2026-12-13 15:39 EST by
  `setup_pc.sh` using nohup (there is no tmux), with stdout and stderr going to `~/ops_poll_silverbolt.log`.
- `git log --oneline -1 -- ops/poll.sh` gives `bc6eb87 ops: live view of the running task (~/ops_live_<pc>.log); loop restarts itself on a new poll.sh`,
  committed 2026-12-13 16:52 -0500. **The running loop's script predates it.** The loop was started 73 min before
  that commit. Its fd 255 points to `ops/poll.sh (deleted)` (the file that has since been replaced). `~/ops_live_silverbolt.log` does not exist.
- Only one `claude -p` is running, and it is this task (child of 52320). Nothing is running in the sim container (`pgrep roslaunch|il_eval` is empty).
- **Not idle after this task:** `ops/silverbolt/tasks/` still has **T029_nodyn_heatmaps** and **T030_shadow_agreement**
  pending (no reports yet). They were pulled in the same cycle as T028, so the old loop will start T029 as soon as it
  has pushed this report. Killing the loop after a fixed `sleep 240` would orphan T029's claude, and the new loop
  would then start a second copy of T029. So I did not use a fixed delay.
- Scheduled a detached watcher instead: `ops/silverbolt/t028/restart_when_idle.sh 52320` (setsid nohup, survives my exit).
  - It waits 120 s, then checks every 20 s until the old loop is idle. Idle means its only child is the inter-cycle `sleep`,
    that sleep is less than 8 min old, and no `claude -p` is running anywhere.
  - It then kills 52320 and its sleep and starts `setsid nohup bash ops/poll.sh silverbolt >> ~/ops_poll_silverbolt.log 2>&1 < /dev/null &`
    from `~/ops_dynamicgap`, which is the same way setup_pc.sh started the loop.
  - It refuses to start a new loop if the old one is still alive or any poll.sh is running. It gives up, changing nothing, after 12 h.
  - It logs to `~/ops_restart_t028.log`.

## Results
- Old loop: PID 52320, pre-bc6eb87 version (no live log, no self-restart).
- Expected sequence: the old loop pushes this report, runs T029, then T030 (both without the live log), runs the heartbeat
  and goes to sleep. The watcher then restarts the loop on bc6eb87. Every task after T030 writes to `~/ops_live_silverbolt.log`.
  From then on the loop also restarts itself whenever a pull brings a new poll.sh, so it won't need another restart like this.

## Problems / needs
- T029 and T030 will not show in the live log, because they run on the old loop. If the live log is wanted for them,
  that has to be decided now: the only way is to interrupt the queue. I did not do that.
- To check the restart: `cat ~/ops_restart_t028.log`, then `pgrep -af "ops/poll.sh"` should show a new PID, and
  `~/ops_live_silverbolt.log` should exist once the next task starts. If the watcher log says "giving up", the old loop is
  still running unchanged.
