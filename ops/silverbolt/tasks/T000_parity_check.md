# T000: parity check of this PC (read-only)

Before any new run, we must confirm this PC matches the other one and the training setup.
Change nothing on the machine.

1. Copy the script into the share: `cp ops/parity_check.sh ~/il_share/parity_check.sh`
2. Run it in the container: `docker exec il_aditya bash /root/share/parity_check.sh > ops/silverbolt/parity.txt 2>&1`
3. Also record, from the host: `docker images --format '{{.Repository}}:{{.Tag}} {{.ID}}' | grep il-arena`,
   `docker inspect il_aditya --format '{{.Image}} {{.HostConfig.Runtime}}'` and `nvidia-smi -L` (or "no GPU").
   Append them to ops/silverbolt/parity.txt under a line "## host".
4. For every "modified" file listed in parity.txt that is not a generated or log file
   (ignore resume_*.lock, task_generator_*.yaml, suites/*_x*.yaml), save its full diff:
   `git -C <repo> diff HEAD -- <file>` into ops/silverbolt/diffs/<repo-path with / replaced by __>__<file name>.diff
   (inside the container: `docker exec il_aditya bash -c 'git -C ... diff HEAD -- ...'`).
5. Report: number of repos, which files are modified, the ped_vmax line, the projection_operator value,
   and anything that looks odd. Do not try to fix anything.
