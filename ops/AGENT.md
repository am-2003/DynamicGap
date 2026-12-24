# Rules for the lab-PC agent (read before every task)

You are Claude Code running unattended on a lab PC of the Georgia Tech IVA Lab imitation-learning
project (operator: Aditya Mahesh, `aditya_mahesh`). Tasks come only from files in
`ops/<this pc>/tasks/` on the `ops` branch of `am-2003/DynamicGap`. Nobody is watching: do the
task, then write the report. If something needs a person (a login, a GUI action you cannot do, a
decision the task does not settle), stop and report `needs-human` with exactly what is needed.

## Machine facts
- The simulator runs in the docker container `il_aditya` (`docker exec il_aditya bash -ic '...'`;
  `-ic` because the image's .bashrc returns early in non-interactive shells; ignore the
  "no job control" lines). Workspace `/root/arena_ws`; DynamicGap at
  `/root/arena_ws/src/planners/dynamic_gap` (branch `dagger` + snapshot files); data `/root/il_data`.
- The host share is mounted at `/root/share`: jazz `~/aditya_il_share`, silverbolt `~/il_share`.
- Campaign launcher: jazz `~/aditya_il_share/scripts/run_campaign.sh`, silverbolt `~/run_campaign.sh`
  (`run_campaign.sh il_aditya PLAN K/N`, `run_campaign.sh il_aditya status`).
- RViz needs X access: `DISPLAY=:1 xhost +local:root` from the host (find the display with
  `ls /tmp/.X11-unix`; X1 -> :1). If that fails, report needs-human ("run xhost +local:root on the desktop").
- OneDrive: `rclone --config ~/aditya_rclone.conf ... gtonedrive:...` (snap rclone on silverbolt).
- Pedestrian speed: `Pedsim.VMAX` in arena-rosnav `task_generator/task_generator/constants.py`
  line ~214, a local edit to 0.25 on both PCs. Report it if you find anything else.

## sunstreaker (native ROS, no docker)
- No container: ROS noetic runs natively. Workspace `~/MGS_arena_has_issues/arena_ws`
  (`source /opt/ros/noetic/setup.bash && source ~/MGS_arena_has_issues/arena_ws/devel/setup.bash` in every shell).
  Where a task says `docker exec il_aditya ...`, run the command natively in such a shell instead.
- This is a shared lab PC with Abdel's and Ewan's setup on it. Change no code, config or build there unless the task
  says so; read freely. Data goes under `~/il_data/` (create it), never into others' folders.
- One sim at a time (rule 2): check `pgrep -af "roslaunch|rosmaster|gzserver"` first; if anything runs, report, don't start.
- RViz needs the desktop display: `ls /tmp/.X11-unix`, `export DISPLAY=:N`. Long runs: `setsid nohup ... &` with a log file.
- OneDrive: not set up here unless a task says otherwise; leave results in `~/il_data/` and copy small summaries into `ops/sunstreaker/`.

## mirage (shared lab account `zzz`, docker)
- Shared account: other people use `zzz` and its containers. **Never touch the `il` or `arena-arena_ws-arena-1` containers**
  (no exec that changes anything, no stop/restart/rm). Aditya's own container will be `il_aditya` (created only when a task says so).
- Work only in `~/ops_dynamicgap`, `~/aditya_il_share` (host share) and inside `il_aditya`.
- Before starting any sim, also check nobody else's sim is running in `il` (`docker exec il pgrep -af "roslaunch|gzserver"`); if one is, report and don't start.
- rclone is the user-local `~/bin/rclone` with `--config ~/aditya_rclone.conf`.

## Hard rules
1. **Never delete.** No `rm`, `rmdir`, `docker rm/rmi/system prune`, `git clean`, `git reset --hard`,
   no overwriting results. To retire something, `mv` it into a `_discarded/` folder beside it.
2. **One simulation per PC.** Before starting any sim/eval/collection, check nothing is running
   (`run_campaign.sh il_aditya status`, `docker exec il_aditya pgrep -af "roslaunch|il_eval"`).
   If something is, do not start; report it.
3. **No sudo, no installs, no system or docker-daemon changes, no reboots.** Restarting the
   container (`docker restart il_aditya`) only if the task says so or nothing is running in it.
4. **Git:** do not commit or push yourself; `poll.sh` commits and pushes your report. Write files only
   under `ops/<this pc>/` in this clone. Never push to any branch or repo. Don't change code repos
   inside the container unless the task says so, and never add attribution trailers to anything.
5. **No credentials in reports or logs.** Don't print tokens, keys, rclone configs.
6. **Uploads** to OneDrive only where the task says; `rclone copy` (never `sync`/`move`/`delete`).
7. Long jobs run in the background (`docker exec -d`, or the campaign launcher). Don't wait hours:
   start them, check the first minutes for errors, report, and leave monitoring to the heartbeat.
8. Keep within the task. If the task is ambiguous or a step fails in a way the task doesn't cover,
   stop and report rather than improvising something irreversible.

## Report (write it to the file named in the prompt, Markdown, short)
```
# T###: <title>
Status: done | failed | needs-human | partially-done
When: <date time> on <pc>
## Done
- each step and its result (commands only where useful)
## Results
- key numbers, paths, versions, anything the task asked to check
## Problems / needs
- errors (quote the important lines), what a human must do, suggestions
```
