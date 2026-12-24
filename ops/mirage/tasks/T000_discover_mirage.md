# T000 (mirage): first look at this PC (read-only, change nothing)

New lab PC for the IL project (Aditya). **Shared account `zzz`**: see the mirage section of AGENT.md; never change the `il` or `arena-arena_ws-arena-1` containers. Nobody knows yet whether it is docker-based. **Change nothing**: no installs, no sudo,
no docker run/pull/restart, no builds, no edits outside `ops/mirage/`. Just look and report.

1. Machine: `hostname`, `whoami`, `groups`, OS (`lsb_release -a`), CPU count, RAM, GPU (`nvidia-smi -L` if present), free disk on
   `/` and `$HOME`, desktop display(s) (`ls /tmp/.X11-unix`), whether tmux, rclone, ffmpeg, git are installed.
2. Docker: is it installed, can this user run it (`docker ps -a`, `docker images`) without sudo? Any `il_aditya` / il-arena container
   or image? If so: which image, created when, mounts (`docker inspect`), and inside it: `/root/arena_ws`, dynamic_gap branch +
   `git log --oneline -3`, `ls /root/il_data`.
3. Native ROS: `/opt/ros/*`, any `~/*arena_ws*` or `~/*/arena_ws` workspaces (owner, last build time, dynamic_gap branch/commit),
   pedsim present? Whose setup is it (other users' homes in /home: just names and sizes, don't read their files)?
4. For each setup found (docker or native), the values that must match jazz/silverbolt (see `ops/silverbolt/done/T032_*.md`):
   `ped_agent.cpp` md5 (force factor 0 patch = 248032250af5…), `Pedsim.VMAX` in task_generator `constants.py` (~line 214, want 0.25),
   `projection_operator` in `dgap_local_planner_params.yaml`, global costmap file md5 (want 1a4b11d6… with 41b5849), whether the
   `shadow_labels_local` dynamic_gap build and the base BC model `aditya_ewan_r0_retrain_seed2/gap_scorer.json` (md5 ba43bd2e…) exist.
5. Is anyone using `il` or the arena container right now (processes inside: `docker exec il ps aux | head`, `docker top`)? Recent activity (last-modified times of their data folders)?
6. Report `ops/mirage/done/T000_discover_mirage.md`: what's there, and a **proposed** plan (numbered commands) to make mirage match
   jazz/silverbolt for running the merged suite, marking every step that needs sudo or changes someone else's setup. Do not run it.
