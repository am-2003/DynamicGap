# T052: final10 formal test part B (not run: the task is on hold)
Status: needs-human
When: 2026-12-24 ~20:35 on jazz

## Done
- I was dispatched T052, but the prompt had no task text, and `ops/jazz/tasks/T052_final10_formal_B.md` does not exist. In commit b1775e2 ("final10: manual run kit; hold the queued final10 tasks", 20:28), Aditya moved it to `ops/jazz/hold/T052_final10_formal_B.md`, together with T050, T051 and silverbolt's T041/T042.
- Tasks run only from `ops/jazz/tasks/`, so I did **not** start anything: no scenario copies, no sim, no campaign. This is the same situation as T051, which was reported as needs-human a few minutes earlier.
- Read-only checks:
  - `docker exec il_aditya pgrep -af "roslaunch|il_eval|gzserver|final10"` found nothing, so no sim is running in the container.
  - On the host, `pgrep -af final10` matched only this agent's own process, which has the task name in its prompt.
  - `run_campaign.sh il_aditya status` lists only old finished evals (hg_iwr_generalization).

## Results
- None. The formal run part B has not been started on jazz.

## Problems / needs
- Aditya: the final10 runs now seem meant to be started by hand with the `ops/final10/` kit (`final10_start.sh`, `final10_jazz.yaml`, watchdog/status scripts). If you want the agent to run T052, move it back to `ops/jazz/tasks/`. Also update it if the Dean wall vmax 0.62 variants (commit bc565e7) should be part of it.
- Poller: this is the second held task it has dispatched (T051 and T052), each time with an empty task body. Before it launches the agent, it should check that the task file still exists in `tasks/` and skip the task if not. T050 was probably dispatched the same way.
