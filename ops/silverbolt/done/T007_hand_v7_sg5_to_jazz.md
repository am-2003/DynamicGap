# T007: after job 2 finishes, restart the 0.25 campaign as shard 1/2

Status: done (switch script is running and waiting; the switch itself has NOT happened yet)
When: 2026-12-14 01:23 EST on silverbolt

## Done
- Step 1 checks (read-only): all as expected, see Results. Job 2 is still running, so nothing was stopped.
- Wrote `~/switch_to_shard1of2.sh` (full text below). Syntax checked with `bash -n`; the stop/move/start part is untested until it fires.
- Started it detached. `pgrep` shows `1009397 bash /home/zaro/switch_to_shard1of2.sh` (own session, parent is no longer this agent). Log: `~/switch_to_shard1of2.log`, first line `01:22:33 waiting for job 2: status.csv has 1 row(s), switching at 2`.

## Results
`status.csv` (1 row):
```
2026-12-13T21:01:13,il_eval_v3_50ped_bottom_left,base_bc,0,5.06,/root/share/evals/pedsim_vmax0.25_projop_off/repeat_v3_50ped_bottom_left_base_bc
```
`campaign.log` (whole file so far):
```
2026-12-13 15:57:31 campaign hg_iwr_generalization_pedsim_vmax0.25_projop_off shard 1/1: 10 jobs
2026-12-13 15:57:31 [1/10] base_bc on il_eval_v3_50ped_bottom_left -> /root/share/evals/pedsim_vmax0.25_projop_off/repeat_v3_50ped_bottom_left_base_bc
2026-12-13 21:01:13   exit 0 after 5.1 h, 150 valid episodes
2026-12-13 21:01:13 [2/10] hg_iwr_r14 on il_eval_v3_50ped_bottom_left -> /root/share/evals/pedsim_vmax0.25_projop_off/repeat_v3_50ped_bottom_left_hg_iwr_r14
2026-12-14 00:15:15   120 valid < 130: top-up chunk 1 (180 episodes requested)
```
md5sums (plan matches the expected value; jazz should compare the other four):
```
0fe8c3c7929a966c287889dcbb57bec0  il_tools/eval_plans/hg_iwr_generalization_vmax025_projoff.yaml
03d93a6cf9681d64f30f4d770e5b3cdc  il_tools/il_eval_campaign
872cc45bf235daa0742339871a4a2fa1  il_tools/il_eval_repeat
05eaf9ba1ec0ce34d568594d3f4c488e  il_tools/il_eval_model
c501bf74e12e88c9211851f68492763e  arena_bringup/configs/benchmark/suites/il_eval_heldout_v2.yaml
```
- `Pedsim.VMAX` is 0.25 (constants.py line 214).
- From the plan, shard 1/2 selects v3, v10 and sg7, as intended.

Job 2 progress (hg_iwr_r14 on v3): 120 valid episodes from chunks 1-4. Chunk 5 gave 0 episodes: `22:59:35 move_base_flex is gone, the remaining episodes are not valid`, then it sat until the time limit (`00:11:42 timeout`). The campaign started a top-up at 00:15:15, which is rerunning chunk 5 in `chunk05_retry1797228915`; its move_base_flex was alive at 01:22 EST. Chunk 6 follows. Chunks 1-4 took about 30 min each, so job 2 should end around 02:15-02:30 EST if neither crashes.

Plan file:
```yaml
# Does HG-DAgger + IWR's sg11 result hold on other held-out scenarios?
# Run with: il_eval_campaign this_file [--shard 1/2]   (paths are inside the il-arena container)
# Jobs run in stage order: the three 50-pedestrian stages (both models) finish before the shelves start.
name: hg_iwr_generalization_pedsim_vmax0.25_projop_off
from_suite: il_eval_heldout_v2.yaml
episodes: 150          # per model per stage (aborted episodes are dropped afterwards)
chunk: 30              # a planner crash loses at most the rest of one chunk
min_valid: 130         # crashes cut chunks short: add chunks until each model has this many valid episodes
max_extra_chunks: 10   # but give up after this many extra chunks (then compare with what there is)
port: 11312
out_root: /root/share/evals/pedsim_vmax0.25_projop_off   # results land on the host disk
models:                        # first model = reference for the tests
  base_bc: /root/il_data/models/aditya_ewan_r0_retrain_seed2
  hg_iwr_r14: /root/il_data/models/aditya_ewan_hg_iwr_r14_seed0
stages:
  # main: held-out open crowds, 50 pedestrians (sg11 already done)
  - il_eval_v3_50ped_bottom_left
  - il_eval_v7_50ped_bottom_right
  - il_eval_v10_50ped_bottom_right
  # then: held-out shelves, 35 pedestrians. move_base_flex crashes more here,
  # so smaller chunks: a crash reruns at most 15 episodes
  - {name: il_eval_sg5_35ped_shelves, chunk: 15}
  - {name: il_eval_sg7_35ped_shelves, chunk: 15}
```

Script `~/switch_to_shard1of2.sh`:
```bash
#!/usr/bin/env bash
# T007: when job 2 (hg_iwr_r14 on v3) of the 0.25 campaign is finished, restart the campaign as
# shard 1/2 (v3, v10, sg7 here; jazz runs shard 2/2 = v7, sg5). Never deletes anything.
# Start: setsid nohup bash ~/switch_to_shard1of2.sh >> ~/switch_to_shard1of2.log 2>&1 < /dev/null &
set -u
NAME=il_aditya
ROOT=$HOME/il_share/evals/pedsim_vmax0.25_projop_off          # = /root/share/evals/... in the container
C=$ROOT/campaign_hg_iwr_generalization_pedsim_vmax0.25_projop_off
PLAN=/root/arena_ws/src/planners/dynamic_gap/il_tools/eval_plans/hg_iwr_generalization_vmax025_projoff.yaml
JOB3=repeat_v7_50ped_bottom_right_base_bc

say() { echo "$(date '+%Y-%m-%d %H:%M:%S') $*"; }
rows() { grep -c . "$C/status.csv" 2>/dev/null; }

say "waiting for job 2: status.csv has $(rows) row(s), switching at 2"
n=0
while r=$(rows); [ "${r:-0}" -lt 2 ]; do
  sleep 20
  n=$((n + 1))
  [ $((n % 90)) -eq 0 ] && say "still waiting ($(rows) row(s)); $(tail -n 1 "$C/campaign.log")"
done
say "job 2 finished: $(tail -n 1 "$C/status.csv")"
sleep 60
say "campaign.log before the stop:"; tail -n 4 "$C/campaign.log"

say "docker restart $NAME"
docker restart "$NAME" || { say "ERROR: docker restart failed; not starting anything"; exit 1; }
sleep 20
left=$(docker exec "$NAME" pgrep -af "roslaunch|il_eval"); rc=$?
# pgrep: 1 = no match (wanted), 0 = something runs, anything else = docker exec or pgrep failed
if [ "$rc" -ne 1 ]; then
  say "ERROR: process check exit $rc, not starting anything. Output: $left"; exit 1
fi
say "nothing running in $NAME"

# job 3's partial output: the folders belong to root, so move them from inside the container
if [ -e "$ROOT/$JOB3" ]; then
  dest=/root/share/evals/_discarded/${JOB3}_silverbolt_$(date +%Y%m%d_%H%M)
  if docker exec "$NAME" mkdir -p /root/share/evals/_discarded &&
     docker exec "$NAME" mv -nT "/root/share/evals/pedsim_vmax0.25_projop_off/$JOB3" "$dest" &&
     [ ! -e "$ROOT/$JOB3" ]; then
    say "moved $JOB3 -> $dest"
  else
    say "ERROR: could not move $JOB3 -> $dest; not starting anything"; exit 1
  fi
else
  say "no $JOB3 folder, nothing to move"
fi

DISPLAY=:1 xhost +local:root || { say "ERROR: xhost failed (needs-human: run xhost +local:root on the desktop); not starting"; exit 1; }

say "starting shard 1/2"
"$HOME/run_campaign.sh" "$NAME" "$PLAN" 1/2 || { say "ERROR: run_campaign.sh failed"; exit 1; }
sleep 300
say "campaign.log after 5 min:"; tail -n 15 "$C/campaign.log"
newest=$(ls -t "$ROOT"/repeat_v10_*/repeat.log 2>/dev/null | head -n 1)
if [ -n "$newest" ]; then
  say "newest v10 repeat.log: $newest"; tail -n 20 "$newest"
else
  say "WARNING: no v10 repeat.log yet"
fi
say "running now:"; docker exec "$NAME" pgrep -af "il_eval_campaign|il_eval_repeat"
say "switch finished"
```

## Problems / needs
- **Differences from the task text.** The `mkdir`/`mv` of job 3's partial output runs through `docker exec`, because those folders belong to root and the host user cannot move them (T002 did the same). The script also stops without starting anything if the docker restart, the move or `xhost` fails, so the PC would then sit idle. Look for `ERROR` in `~/switch_to_shard1of2.log`.
- **Clocks:** the container is on CST, one hour behind the host (EST). `campaign.log`, `status.csv` and `repeat.log` use container time; `switch_to_shard1of2.log` uses host time.
- **v3 may not be skipped completely.** If the chunk 5 retry also gives no episodes, the restarted shard will run chunk 5 again (up to about 75 min if it crashes again) before moving on to v10. If the retry works, all v3 chunks are skipped as expected.
- **Until the switch is over:** do not restart the container or start another sim here. The script would also be lost on a host reboot or desktop logout, and would wait forever if the campaign died before job 2 finished (it logs a "still waiting" line every 30 min).
- **To check afterwards:** `~/switch_to_shard1of2.log` should end with `switch finished`, and `campaign.log` should show `shard 1/2: 6 jobs` and `[3/6] base_bc on il_eval_v10_50ped_bottom_right`.
