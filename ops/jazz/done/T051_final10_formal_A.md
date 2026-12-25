# T051: final10 formal test part A (not run, the task is on hold)
Status: needs-human
When: 2026-12-24 ~20:35 on jazz

## Done
- I was dispatched T051, but `ops/jazz/tasks/T051_final10_formal_A.md` does not exist. In commit b1775e2 ("final10: manual run kit; hold the queued final10 tasks", 20:28) Aditya moved it to `ops/jazz/hold/T051_final10_formal_A.md`. T050, T052 and silverbolt's T041/T042 were moved to hold in the same commit.
- Tasks run only from `ops/jazz/tasks/`, so I did **not** start anything: no scenario copies, no sim, no campaign. Most likely the dispatch raced the hold commit, because the poller picked T051 up from a queue state older than the hold.
- Read-only check: `docker exec il_aditya pgrep -af "roslaunch|il_eval"` returned nothing, so no sim is running on jazz. `run_campaign.sh il_aditya status` lists only old finished evals.

## Results
- None. The formal 65-episode run (stages 1–5) has not been started on jazz.

## Problems / needs
- Aditya: the final10 runs now seem meant to be started by hand with the `ops/final10/` kit (`final10_start.sh`, `final10_jazz.yaml`, walltest scripts). If you want the agent to run T051 instead, move it back to `ops/jazz/tasks/`, and update the stage list or YAML if the Dean wall vmax 0.62 variants (commit bc565e7) should replace stages 1–2.
- Poller: it dispatched a task that had already been moved to `hold/`. It should check that the task file still exists in `tasks/` right before it launches the agent.
