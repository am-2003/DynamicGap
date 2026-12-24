# T028: restart this PC's agent loop on the current ops/poll.sh (gives ~/ops_live_silverbolt.log)

Aditya asked for silverbolt's live log. The running loop (`bash ops/poll.sh silverbolt`, started days ago) is an old
version without the live log. Do not touch any sim. Aditya authorised it.

1. Check that no other `claude -p` task is running besides you, and nothing else is pending in `ops/silverbolt/tasks/`
   after this one. Show `git log --oneline -1 -- ops/poll.sh` and whether the running loop's script predates it.
2. Write your report now (this task is complete once the restart is scheduled).
3. Schedule a detached restart that happens after this task's report has been pushed and you have exited, e.g.
   `setsid nohup bash -c 'sleep 240; pkill -f "ops/poll.sh silverbolt"; sleep 2; cd ~/ops_dynamicgap && setsid nohup bash ops/poll.sh silverbolt >> ~/ops_poll_silverbolt.log 2>&1 < /dev/null &' >/dev/null 2>&1 < /dev/null &`
   (adjust to how this PC's loop was started; it must survive your exit and must not kill a running task).
The next task will then write to `~/ops_live_silverbolt.log`.
