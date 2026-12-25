# T039: pedestrian speed per sim second vs RTF from existing recordings
Status: done
When: 2026-12-24 19:05–19:45 EST on silverbolt (analysis only; no sim started or stopped, nothing deleted)

## Short answer
- **The hypothesis holds.** Pedsim moves peds at a fixed **wall-clock** speed of about 0.88 × VMAX:
  - The median over 147 bag episodes is 0.879 × VMAX (range 0.81–0.90).
  - This holds at every RTF from 0.38 to 0.97, on all 3 PCs, for both VMAX 0.25 and 0.5.
  - So the speed per **sim** second is about 0.88 × VMAX / RTF.
- **Per sim second, 0.5 peds on jazz and silverbolt compared with sunstreaker 0.25:**
  - **50-ped maps (v3, v7, v10; RTF about 0.58):** 0.74–0.75 m/s, against **0.54 m/s** on sunstreaker (RTF 0.40). That is **about 1.4× faster, not 2×.**
  - **35-ped shelves maps (sg5, sg7; RTF 0.86–0.90):** 0.49–0.51 m/s. That is **about the same as sunstreaker 0.25** (0.91–0.95×).
  - Silverbolt's own 0.25 runs (RTF 0.59) give 0.37 m/s. That is **0.69× sunstreaker**: our 0.25 peds are slower in sim time than sunstreaker's 0.25 peds.
- **To match sunstreaker's 0.54 m/s per sim second, set VMAX ≈ 0.61 × RTF.** That is about **0.36** at RTF 0.59 (50-ped maps on jazz or silverbolt) and about 0.55 at RTF 0.9.
- **Pedsim's own reported `twist` is also 0.90 × VMAX at every RTF.** So pedsim's velocity is in metres per wall second.

## Done
- Pre-check: `run_campaign.sh il_aditya status` was idle, and `pgrep roslaunch|il_eval` in il_aditya found nothing. T038 had finished.
- `t039/t039_extract.py` runs inside il_aditya and reads with `rosbag` only.
  - **Episode window:** from `reset k` to `begin k+1` in episodes.csv. The last episode of each session is skipped because it has no end row.
  - **RTF:** Δsim / Δwall over that window.
  - **Ped speed:**
    - Uses `/pedsim_simulator/pedsim_agents_data` from reset + 2 s onward.
    - Each ped's displacement is measured over intervals of about 0.5 s sim.
    - An interval counts as moving above 0.05 m/s. Jumps above 3 m/s are dropped.
    - The value is the median over all moving intervals.
  - **Wall speed:** the same intervals with dt_wall = dt_sim / RTF of the episode.
  - Also recorded: the median `forces.vmax` and the |twist| that pedsim publishes.
  - **Effective VMAX:** taken from the `arena-rosnav.diff` recorded with each session. `forces.vmax` in the bag agreed for every episode (0.5 or 0.25).
  - Sources are listed in `t039/sources.json`.
- **Summer CSV** (T035 session `~/il_share/t035/session`, sunstreaker, June 2026):
  - Sim speed is computed for all 50 episodes.
  - Wall time exists only where T035 read it off the video: episodes 4–5, RTF 0.4266.
- **Jazz's 0.5 evals (v3, v10, sg7) on OneDrive** (`gtonedrive:il_evals_pedsim_vmax0.5/`) have **no bags**, only episodes.csv, videos and metrics.
  - I `rclone copy`'d only the episodes.csv and diffs to `~/il_share/t039/jazz_vmax0.5_episodes/`.
  - `t039_rtf_only.py` gives their per-episode RTF (1028 episodes).
  - The plot marks their predicted speed (0.879 × 0.5 / RTF), labelled "RTF only, predicted".
  - The v7 and sg5 folders in that OneDrive directory are silverbolt's own sessions (same session names as `~/il_share/evals`). They were measured from the local bags.
- `t039/t039_plot.py` merges everything and writes the CSV, the per-source summary and the scatter plot.

## Results
Files in `ops/silverbolt/t039/`:
- `ped_speed_vs_rtf.csv`: 1225 rows. 147 bag episodes, 50 summer, and 1028 jazz rows with RTF only.
- `ped_speed_vs_rtf.png`: left panel is speed per sim second against RTF, right panel is speed per wall second. Colour is VMAX, marker is PC.
- `summary_by_source.csv`, `ped_speed_vs_rtf_bags.csv` (bag rows only), `jazz_vmax0.5_rtf.csv`, `log_extract.txt`, and the scripts.

| source | PC | VMAX | eps | RTF median (range) | ped m/sim-s | ped m/wall-s | wall/VMAX |
|---|---|---|---|---|---|---|---|
| v7 eval, Dec 8 (base_bc + hg_iwr) | silverbolt | 0.5 | 12 | 0.587 (0.58–0.60) | **0.741** | 0.436 | 0.87 |
| sg5 eval, Dec 9 | silverbolt | 0.5 | 35 | 0.899 (0.88–0.93) | **0.493** | 0.444 | 0.89 |
| v3 eval (OneDrive, no bag) | jazz | 0.5 | 353 | 0.584 (0.55–0.60) | 0.75 (pred.) | – | – |
| v10 eval (OneDrive, no bag) | jazz | 0.5 | 300 | 0.589 (0.56–0.61) | 0.75 (pred.) | – | – |
| sg7 eval (OneDrive, no bag) | jazz | 0.5 | 375 | 0.861 (0.83–0.89) | 0.51 (pred.) | – | – |
| T025 v7 no-dyn | silverbolt | 0.25 | 10 | 0.591 | 0.371 | 0.220 | 0.88 |
| T027 v2–v6 no-dyn | silverbolt | 0.25 | 10 | 0.588 | 0.373 | 0.220 | 0.88 |
| T035 canon summer | silverbolt | 0.25 | 10 | 0.594 | 0.371 | 0.221 | 0.88 |
| T036 abdel v7 no-groups | silverbolt | 0.25 | 10 | 0.763 | 0.291 | 0.223 | 0.89 |
| T037 merged suite | silverbolt | 0.25 | 20 | 0.843 (0.58–0.97) | 0.259 (0.21–0.38) | 0.216 | 0.86 |
| ewan 12-22/23 T039b copy, 3 sessions (v2v11_partial, v3v11, noncomp) | sunstreaker | 0.25 | 30 | 0.401 (0.38–0.45) | **0.539** | 0.216 | 0.86 |
| ewan 12-22 (T039b copy) | jazz | 0.25 | 10 | 0.575 (0.54–0.58) | 0.382 | 0.217 | 0.87 |
| summer 2026-06 CSV | sunstreaker | not recorded | 50 | 0.427 (eps 4–5 only) | 0.516 | 0.216 (eps 4–5) | (0.87 if VMAX 0.25) |

- **T037 alone shows the effect within one source.** Its episodes at RTF 0.58 give 0.38 m/sim-s and those at RTF 0.97 give 0.21. Wall speed stays at 0.20–0.22 m/s.
- **The summer session behaves exactly like VMAX 0.25 at RTF 0.43.**
  - This corrects T035's "2.3× faster".
  - That figure compared summer per-sim speed (0.51) with our per-wall cruise speed (0.225).
  - Measured the same way (per sim second), summer peds are 0.516 / 0.371 = **1.39×** our silverbolt 0.25 peds.

## Problems / needs
- **Wall time is approximate.** The bags carry sim time only (no wall clock, no /clock topic), so wall speed uses the episode-mean RTF. Speed changes within an episode cannot be seen.
- **Slightly lower wall speed at high RTF.** Episodes with RTF above 0.9 (T037 il_crowd scenes) show 0.20–0.21 m/s against 0.22 elsewhere, about 6% lower. Wall speed is approximately constant, not exactly. This may come from crowding in those scenes.
- **No ped speed for jazz's 0.5 evals.** Their bags were not uploaded, so their sim speed is predicted from their measured RTF.
  - Jazz's own 0.25 session follows the same line (0.87 × VMAX), which supports the prediction.
  - If jazz still has those bags locally, jazz can run `t039_extract.py` on them to confirm.
- **One of my intermediate files was overwritten.** I overwrote my own intermediate `~/il_share/t039/out/ped_speed_vs_rtf.csv` (bag rows) with the merged CSV. Its contents are kept as `ped_speed_vs_rtf_bags.csv` (copied before the overwrite). No other results were touched.
- **New local files** (zaro-owned except `out/`, which is root-owned): `~/il_share/t039/` with `scripts/`, `out/` and `jazz_vmax0.5_episodes/`, about 300 KB.
- **Suggestion:** if the aim is matching sunstreaker's per-sim crowd speed, set VMAX per scenario as about 0.61 × that scenario's RTF on the PC. Or compare runs in wall-clock terms.
- Nothing needs a human.
