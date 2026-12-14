# T010: add sg11 (both models) to the 0.25 / filter-off campaign, after shard 1/2
Status: done
When: 2026-12-14 09:38 EST (host clock) on silverbolt

sg11 is queued, not running yet: a detached host script waits for shard 1/2 to finish, then starts it.
Shard 1/2 was not touched. `campaign.log` and `repeat.log` times are container time (CST, 1 h behind the host).

## Results
**Stage** (suite md5 is still `c501bf74e12e88c9211851f68492763e`, stage at line 87):
- name `il_eval_sg11_50ped`, 50 pedestrians (also counted in `smartgap_scenario11.json`: 50 dynamic, 0 static obstacles)
- map `gru_learn`, timeout 120
- The shelves stages sg5/sg7 use the same map `gru_learn`. The shelves are static obstacles in the scenario file
  (sg5 has 3, sg11 has none), so sg11 is not a shelves stage and is listed plain, with chunk 30.

**Plan** `il_tools/eval_plans/hg_iwr_sg11_vmax025_projoff.yaml` (md5 `30b0e08c354218a1e9a91622419bef5d`).
The original plan is unchanged (md5 `0fe8c3c7929a966c287889dcbb57bec0`). `diff` original new:
```
4c4
< name: hg_iwr_generalization_pedsim_vmax0.25_projop_off
---
> name: hg_iwr_generalization_pedsim_vmax0.25_projop_off_sg11
16,23c16
<   # main: held-out open crowds, 50 pedestrians (sg11 already done)
<   - il_eval_v3_50ped_bottom_left
<   - il_eval_v7_50ped_bottom_right
<   - il_eval_v10_50ped_bottom_right
<   # then: held-out shelves, 35 pedestrians. move_base_flex crashes more here,
<   # so smaller chunks: a crash reruns at most 15 episodes
<   - {name: il_eval_sg5_35ped_shelves, chunk: 15}
<   - {name: il_eval_sg7_35ped_shelves, chunk: 15}
---
>   - il_eval_sg11_50ped
```

**Dry run** `--shard 1/1 --dry-run`: exactly 2 jobs, both `--episodes 150 --chunk 30 --port 11312`:
- `[1/2] base_bc on il_eval_sg11_50ped` -> `repeat_sg11_50ped_base_bc`
- `[2/2] hg_iwr_r14 on il_eval_sg11_50ped` -> `repeat_sg11_50ped_hg_iwr_r14`

**Waiter**: `pgrep` shows `1979095 bash /home/zaro/start_sg11_after_shard.sh`, in its own session with no terminal. First log line:
```
2026-12-14 09:37:07 waiting for a comparison line after 2026-12-14 04:57 and 2 idle checks in a row; last line: 2026-12-14 04:57:58 [5/6] base_bc on il_eval_sg7_35ped_shelves -> ...
```

**Shard 1/2 now**: job 5/6 (sg7 base_bc), chunk 10/10 started 08:31:24. Still to come: its top-up chunks (T009 expected
them), job 6/6 (sg7 hg_iwr_r14) and the comparison.

## Done
- Wrote the plan, diffed it and did the dry run. Both model folders exist.
- Wrote `~/start_sg11_after_shard.sh` with the steps from the task. Additions: it logs a "still waiting" line about once an
  hour, and counts the container as idle only if `docker exec` works (a stopped container also prints nothing).
- Before starting it, tested its checks:
  - the finish check says "no" on the real log, "no" on an older comparison line and "yes" on a newer one
  - the idle check says "no" with the sim running and "no" for a missing container
  - the `VMAX` 0.25 and `projection_operator: false` checks pass on the current files
- Not tested: the `xhost` and start steps, which only run when the shard is done. `DISPLAY=:1 xhost` answers now and
  already lists `LOCAL:`.
- Started it with `setsid nohup ... < /dev/null &`, the same way as the T007 switch script.

## Problems / needs
- Nothing needed from a person now.
- If shard 1/2 dies before its comparison step, or the PC reboots, sg11 will not start. After a crash the script keeps
  waiting; after a reboot it is gone and has to be started again (command in the script's header).
- For the heartbeat: watch `~/start_sg11_after_shard.log`. Success ends with `finished`; `ERROR:` means sg11 did not start.
- Do not start another sim here between the end of the shard and the sg11 start.
- The dry run left its job list in the new `campaign_..._sg11/campaign.log` (08:36:48), which is not a real run. The checks
  left one small temp folder in `/tmp`.
