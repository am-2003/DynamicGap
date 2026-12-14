# T009: run shard 2/2 of the 0.25 / filter-off campaign on jazz (stages v7 and sg5)
Status: done
When: 2026-12-14 01:21-01:35 EST on jazz

**The campaign is running.** It started at 01:22:07 EST. At 01:34:43 it had finished 9 episodes and was on the 10th.
All step-2 checks match. One live check was not exactly as the task expected: **now and then one of the 50
pedestrians has vmax 0.0025 instead of 0.25** (see "Pedestrian speed").

The container clock is one hour behind the host (CST, not EST), so the logs say 00:22:07.

## Done
1. Nothing was running, in `il_aditya` or elsewhere on the PC.
2. All versions, local edits and checksums match (table below).
3. Wrote the plan (the file did not exist before). md5 `0fe8c3c7929a966c287889dcbb57bec0`, as required. The dry run lists the 4 expected jobs.
4. Wrote `SETUP.txt`. I have not seen silverbolt's, so the layout may differ; it has everything the task lists.
5. `DISPLAY=:1 xhost +local:root` worked.
6. Started with `~/aditya_il_share/scripts/run_campaign.sh il_aditya PLAN 2/2`.
7. Checked the live sim (read-only) and the first 12 minutes of logs.

## Results
### Checks
| Item | Value | OK |
|---|---|---|
| arena-rosnav HEAD | `b9a337ace` | yes |
| arena-rosnav edits | `constants.py`, `continuous_gap_selection_tool.{cpp,h}` | yes |
| constants.py line 214 | `VMAX = lp("VMAX", 0.25)`, the only change in the file | yes |
| simulation-setup HEAD | `fc62229ae` | yes |
| simulation-setup edits | only `projection_operator: true` -> `false` | yes |
| dynamic_gap HEAD | `3cdf8f189` | yes |
| dynamic_gap edits | only in `il_tools/`, `docker/`, `rviz/` | yes |
| `il_eval_campaign` md5 | `03d93a6cf9681d64f30f4d770e5b3cdc` | yes |
| `il_eval_repeat` md5 | `872cc45bf235daa0742339871a4a2fa1` | yes |
| `il_eval_model` md5 | `05eaf9ba1ec0ce34d568594d3f4c488e` | yes |
| base_bc / hg_iwr_r14 | `36c34f14b1` / `5f37989ee5` | yes |
| `il_eval_heldout_v2.yaml` md5 | `c501bf74e12e88c9211851f68492763e` | **compare with silverbolt's T007** |

- The edits listed are to tracked files. Untracked files also exist (extra suites, scenarios, `.orig` copies, il_tools scripts).
- There were no old v7 or sg5 chunk suites on jazz that the tool could have reused by mistake.

### Dry run (`--shard 2/2 --dry-run`, command lines left out)
```
campaign hg_iwr_generalization_pedsim_vmax0.25_projop_off shard 2/2: 4 jobs
[1/4] base_bc on il_eval_v7_50ped_bottom_right -> /root/share/evals/pedsim_vmax0.25_projop_off/repeat_v7_50ped_bottom_right_base_bc
[2/4] hg_iwr_r14 on il_eval_v7_50ped_bottom_right -> /root/share/evals/pedsim_vmax0.25_projop_off/repeat_v7_50ped_bottom_right_hg_iwr_r14
[3/4] base_bc on il_eval_sg5_35ped_shelves -> /root/share/evals/pedsim_vmax0.25_projop_off/repeat_sg5_35ped_shelves_base_bc
[4/4] hg_iwr_r14 on il_eval_sg5_35ped_shelves -> /root/share/evals/pedsim_vmax0.25_projop_off/repeat_sg5_35ped_shelves_hg_iwr_r14
```
v7 runs in chunks of 30 episodes, sg5 in chunks of 15.

### First status lines
```
2026-12-14 00:22:07 campaign hg_iwr_generalization_pedsim_vmax0.25_projop_off shard 2/2: 4 jobs
2026-12-14 00:22:07 [1/4] base_bc on il_eval_v7_50ped_bottom_right -> .../repeat_v7_50ped_bottom_right_base_bc
2026-12-14 00:22:07 base_bc: 5 x 30 episodes of il_eval_v7_50ped_bottom_right (il_eval_v7_50ped_bottom_right_x30.yaml), port 11312, ...
2026-12-14 00:22:07 chunk 1/5 starting
```

### Live sim
- `projection_operator`: `false`
- `/learned_gap_scorer`: `true`, with the base_bc model
- `episodes.csv` is growing, about 80 s per episode. Outcomes are only computed when a chunk ends.
- `move_base_flex` is up. `launch.log` has 3 tracebacks, all from the benchmark's normal relaunch at the start. The 0.5 campaign's v7 log has the same kinds.

### Pedestrian speed
- Three samples of `/pedsim_agents/input`, 50 pedestrians each: 148 readings of 0.25 and 2 of 0.0025 (agent36 in sample 1, agent19 in sample 3).
- The configured speed is right. 0.0025 is 0.25 x 0.01, and `pedsim_agents/states/__init__.py` applies that 0.01 factor when a pedestrian reaches its current target.
- Both were in the `TALKING` state, so most likely they had reached the pedestrian they were talking to. I read this from the code and did not trace it live.
- This is existing pedsim behaviour, not a jazz setting: both PCs are on pedsim_ros `8459005f38`. Silverbolt should show it too.

## Problems / needs
- **No action needed to keep it running.** Do not open another sim on jazz until it ends (about 20 h by the task's estimate).
- **Compare the suite md5** above with silverbolt's T007 report, which was not there yet.
- The comparison written at the end on jazz covers only v7 and sg5. The full one needs both PCs' results together.
- `nvidia-smi` still fails on jazz (driver/library mismatch, known since T000). It does not affect this run: the container has no GPU, and the eval uses software rendering.

Files to watch, under `~/aditya_il_share/evals/`:
- `hg_iwr_generalization_vmax025_projoff_2of2.out` (overall log)
- `pedsim_vmax0.25_projop_off/campaign_hg_iwr_generalization_pedsim_vmax0.25_projop_off/campaign.log`, and `status.csv` beside it (one row per finished job)
- `pedsim_vmax0.25_projop_off/repeat_*/repeat.log` (totals after each chunk)
- `run_campaign.sh status` does not find this campaign's `campaign.log`, because it is one folder deeper than the script looks. It does show the `.out` and the running processes.
