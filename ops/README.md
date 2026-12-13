# ops: task channel to the lab PCs

The `ops` branch of `am-2003/DynamicGap` carries tasks to the lab PCs and their reports back.
It holds no code; the code lives on `dagger` / `snapshot_tool`.

```
ops/
  AGENT.md              rules every PC agent follows (read with every task)
  poll.sh               the loop on each PC: pull, run new tasks with Claude Code, push reports
  heartbeat.sh          short machine status, pushed every ~30 min
  setup_pc.sh           one-time setup on a PC (deploy key, clone, start the loop)
  <pc>/tasks/T###_*.md  tasks for that PC (written by Aditya)
  <pc>/done/T###_*.md   the PC agent's report for each task (+ .log: the raw agent output)
  <pc>/heartbeat.md     latest status: running jobs, campaign log tails, disk
```

**Flow.** A task file appears in `ops/<pc>/tasks/`. Within `OPS_INTERVAL` (10 min) `poll.sh` on that
PC pulls it, runs `claude -p` with `AGENT.md` + the task, and pushes `ops/<pc>/done/<task>.md`.
A task is done once its report exists; it never runs twice. To rerun, add a new task.

**Who writes what.** Tasks and `AGENT.md`: Aditya. Each PC writes only under
`ops/<its name>/done/` and `ops/<its name>/heartbeat.md`, so pulls never conflict.

**Watch the running task live:** `tail -f ~/ops_live_<pc>.log` (each command the agent runs and its output, as it happens).

**Stop a PC's loop:** `touch ~/ops_dynamicgap/STOP` (it exits at the next cycle), or `pkill -f ops/poll.sh` / `tmux kill-session -t ops`.
