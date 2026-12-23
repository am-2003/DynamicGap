# T037: upload the Ewan-replication DynamicGap run (T035/T036) to OneDrive
Status: done
When: 2026-12-23 10:08–10:12 EST on jazz

## Done
1. **Collected the files into `/root/share/ewan_replicate_jazz/`** (host path `~/aditya_il_share/ewan_replicate_jazz/`). I used `cp -a` only.
   - `ewan_replicate_1222/`: sessions, bags and `metrics_positions.csv`. The file list and sizes are identical to the source.
   - `ewan_replicate_1222_launch.log`.
   - `ewan_replicate_1222.yaml`, from `arena_bringup/configs/benchmark/suites/`.
   - `t036_scoring_ewan_daniel_1222/`: T036's `score.csv`, `score_contacts.csv` and the scorer script.
   - `README.md`, containing what the task listed. A copy is at `ops/jazz/t037/README.md`.
     - The share folder belongs to root, so I wrote the README from inside the container with noclobber on.
2. **Uploaded with `rclone copy`** to `gtonedrive:ewan_replicate_1222/jazz/`. It exited 0.

## Results
- Local: 46 objects, 995.740 MiB (1044109557 bytes).
- OneDrive: 46 objects, 995.740 MiB (1044109557 bytes).
- `rclone check --size-only`: 0 differences, 46 matching files.
- I re-checked the README's main claim against `metrics_positions.csv`. 50ped_daniel had contact in 5/50 episodes, all 5 on v6, and 50/50 reached the goal.

## Problems / needs
- **T036's scores are for a different run.** They come from the `ewan_daniel_1222` run (gru_learn `0..9.json`, 14/50 collision episodes), not from this one. I uploaded them in a subfolder labelled that way, and the README says so. That run's raw data was not uploaded; the task did not ask for it.
- **The 25 airport_lanes episodes are unscored.** `metrics_positions.csv` covers only the 50 daniel episodes; the airport episodes are in the bags. The README says this too.
- I started no sim and deleted nothing.
