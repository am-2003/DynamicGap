# T023: round 2 of the nodg_s5 checkpoint pick (top 4 of round 1 x 40 episodes)
Status: done (round 2 started and running; the heartbeat takes over monitoring)
When: 2026-12-22 19:53–21:10 EST on silverbolt (container clock is CST, 1 h behind; log times below are container time)

## Done
1. **Round 1:** still running when I started (ep0090 of 21). I checked every 5 min. The last episode finished at 19:38 and the log ended with
   `picked ep0040 -> /root/il_data/models/mgs1222_nodg_s5_seed0/picked` at 19:55 CST (20:55 EST). That was about 2 min past the
   60-min limit: the sims were all done and the tool was only writing its per-model reports, so I waited instead of stopping.
   Afterwards no il_pick_ckpt, il_eval_model or roslaunch was running.
2. **il_tools:** `git fetch .../DynamicGap mgs_bc && git merge --ff-only FETCH_HEAD` returned "Already up to date". HEAD is **4734b48**
   (branch `mgs_bc`). Round 1 had already run with this code: its log shows the `left out ... < --min-valid 6` lines.
3. **Re-rank:** before running `--report-only` I copied round 1's `<run>/picked/` to
   `/root/il_data/models/mgs1222_nodg_s5_seed0/picked_round1_orig/` (cp -a), because `--report-only` also rewrites `picked/`.
   The re-rank (exit 0) gave the same table as round 1's own ranking and picked ep0040 again.
   I copied summary.csv to `ops/silverbolt/mgs1222_nodg_s5_round1_summary.csv`.
4. **Suite:** created `arena_bringup/configs/benchmark/suites/il_select_v1_x10.yaml`. It did not exist before. Diff from il_select_v1.yaml:
   ```
   5c5   <   episodes: 2   >   episodes: 10
   15c15 <   episodes: 2   >   episodes: 10
   25c25 <   episodes: 2   >   episodes: 10
   35c35 <   episodes: 2   >   episodes: 10
   ```
   Nothing else changed. The new file is owned by root, mode 644.
5. **Round 2:** first confirmed `run_campaign.sh status` showed "nothing running" and pgrep found nothing. Launched at **20:59 EST**
   (19:59:07 CST) with the task's command and `--only ep0040,ep0030,ep0100,ep0025 --min-valid 30`.
   Log: `/root/il_data/evals/mgs1222_nodg_s5_pick_r2.log`, output: `/root/il_data/evals/mgs1222_nodg_s5_pick_r2`.
   After 10 min, ep0040 had started 14 of its 40 episodes (episodes.csv), the bag was recording and there were no errors in the pick log.

## Results
Re-ranked round 1 (fixed code; collision episodes / valid, then contact s per valid episode, then goals):
```
rank model  coll/valid contact_s/ep goals
  1 ep0040    4/8   3.68   8
  2 ep0030    4/8   5.04   8
  3 ep0100    6/8   7.18   8
  4 ep0025    6/8   7.23   8
  5 ep0050    6/8   9.06   8
  6 ep0020    6/7  11.05   7
  7 ep0090    7/8   6.32   8
  8 ep0055    7/8   7.43   8
  9 ep0070    7/8   8.23   8
 10 valbest   7/8   9.36   8
 11 ep0060    7/8  10.03   8
 12 ep0085    7/8  10.73   8
 13 ep0005    8/8   8.25   8
left out (< 6 valid): ep0010 (4), ep0015 (5), ep0035 (2), ep0045 (2), ep0065 (2), ep0075 (5), ep0080 (4), ep0095 (5)
```
**TOP4 = ep0040,ep0030,ep0100,ep0025**

Per model, from summary.csv (all models have status completed, 0 timeouts, and every valid episode reached the goal):

| model | eps | valid | coll eps | contacts | contact s | goals | mean t-goal s | min ped m |
|---|---|---|---|---|---|---|---|---|
| ep0005 | 8 | 8 | 8 | 42 | 66.00 | 8 | 54.31 | 0.020 |
| ep0010 | 5 | 4 | 3 | 19 | 27.14 | 4 | 55.37 | 0.019 |
| ep0015 | 6 | 5 | 5 | 22 | 34.23 | 5 | 49.30 | 0.009 |
| ep0020 | 8 | 7 | 6 | 48 | 77.37 | 7 | 70.28 | 0.018 |
| ep0025 | 8 | 8 | 6 | 32 | 57.87 | 8 | 46.99 | 0.038 |
| ep0030 | 8 | 8 | 4 | 25 | 40.29 | 8 | 53.31 | 0.026 |
| ep0035 | 3 | 2 | 0 | 0 | 0.00 | 2 | 38.50 | 0.535 |
| ep0040 | 8 | 8 | 4 | 16 | 29.42 | 8 | 51.49 | 0.058 |
| ep0045 | 3 | 2 | 0 | 0 | 0.00 | 2 | 38.00 | 0.687 |
| ep0050 | 8 | 8 | 6 | 41 | 72.51 | 8 | 47.43 | 0.047 |
| ep0055 | 8 | 8 | 7 | 37 | 59.45 | 8 | 63.87 | 0.015 |
| ep0060 | 8 | 8 | 7 | 38 | 80.26 | 8 | 59.80 | 0.011 |
| ep0065 | 3 | 2 | 1 | 4 | 6.62 | 2 | 52.00 | 0.135 |
| ep0070 | 8 | 8 | 7 | 45 | 65.84 | 8 | 49.99 | 0.008 |
| ep0075 | 6 | 5 | 5 | 16 | 26.66 | 5 | 49.69 | 0.074 |
| ep0080 | 5 | 4 | 4 | 16 | 19.33 | 4 | 48.74 | 0.166 |
| ep0085 | 8 | 8 | 7 | 55 | 85.87 | 8 | 58.31 | 0.019 |
| ep0090 | 8 | 8 | 7 | 29 | 50.52 | 8 | 47.62 | 0.011 |
| ep0095 | 6 | 5 | 3 | 9 | 16.64 | 5 | 56.60 | 0.061 |
| ep0100 | 8 | 8 | 6 | 38 | 57.45 | 8 | 53.55 | 0.016 |
| valbest | 8 | 8 | 7 | 45 | 74.87 | 8 | 64.80 | 0.019 |

**Round 2 timing:** started 20:59 EST (19:59 CST). The first model is running at about 1.4 episodes/min, i.e. about 30 min per model.
ETA is about **23:00–23:30 EST** with report writing (round 1 needed about 17 min for that); allow up to about 00:30 EST if crashes or
relaunches slow it, which is the task's 3.5 h estimate. When it is done, the log ends with `picked <model>` and `<run>/picked/` is overwritten.
Round 1's pick is kept in `picked_round1_orig/` and in the round-1 log.

Pedsim VMAX is unchanged: `constants.py:214  VMAX = lp("VMAX", 0.25)`.

## Problems / needs
- Round 1: crashes cut 8 of 21 models short ("move_base_flex is gone, the remaining episodes are not valid"; e.g. ep0035, ep0045
  and ep0065 have only 2 valid episodes), so ep0035/ep0045 (0 contacts in 2 eps) were left out by --min-valid and are not in round 2.
  Aditya may want to re-check them.
- The round-2 ep0040 launch.log shows a full ROS shutdown and restart shortly after startup (`Initiating shutdown!`, rosmaster
  exit -15, rviz exit -6), then a fresh start_trials launch. Episodes have kept running since, so it looks like il_eval_model's
  normal relaunch. Worth checking in the final log whether any model ends below 30 valid episodes.
- There is an orphaned process in the container: PID 1663454 `move_base_legacy_relay.py`, started Mon Dec 14 23:46, left over from an
  older launch. I did not touch it. Restarting the container while it is idle would clear it.
