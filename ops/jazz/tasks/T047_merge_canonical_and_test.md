# T047 (jazz): merge the canonical environments into the amended suite and do one DynamicGap test pass (after T046)

Aditya authorised this. Goal: a 10–20 stage suite that makes DynamicGap collide more than the current suites, checked with one
test pass before a formal 200-run test across PCs (that comes later, only if this pass shows more collisions). No deletions,
no code changes; scripts in `ops/jazz/t047/`. One sim at a time.

## Stages (20)
1. T046's 10 stages from `amended_v6v11_1224.yaml` (as finally adjusted by T046).
2. The 6 T045 drafts that reproduced a contact (`ops/jazz/t045/results.md`): `col_headon_v6_1`, `col_samedir_v11_1`,
   `col_stopped_v11_1`, `col_crowdcross_v11_2`, `col_singlecross_v6_2`, `col_singlecross_bc5_1` (keep their own timeouts).
3. Dean's v7 without groups: `ops/silverbolt/t034/dean_clusters_6x4_tight_sp0.65_v7_nogroups.json` (md5 a0b0a712…; contact in 10/10
   episodes on silverbolt T036), timeout 120 s.
4. Three summer-video canonical scenarios from silverbolt T035 (`gtonedrive:canonical_summer_video/scenarios/`, rclone with the OneDrive
   config only): `canon_summer_2500_trapped`, `canon_summer_2658_dense`, `canon_summer_3533_dead_end` (timeout 30 s). Skip
   `2858_boxed_in` (0/5 in T035). Check md5s against silverbolt's report if given.
Install new files without overwriting. Suite `amended_v6v11_canon_1224.yaml`, peds ascending within each group (RViz stale
circles), header comment listing each stage's source. Copy suite + all scenario files to `ops/jazz/t047/` and upload to
`gtonedrive:amended_v6v11_1224/merged/`.

## One test pass
DynamicGap, **3 episodes per stage** (60 episodes), setup exactly as T044/T046 (static-map global planner, ff 0, VMAX 0.25,
projop off, shadow labels, recorded, mbf watchdog). Score with `score_t038.py` (run `jazz_merged_canon`).
Report (short): per-stage contact eps /3, contacts, min distance, goals/timeouts; overall contact-episode rate, compared with the
existing baselines on this setup: best_case v5 6/50 (12%), Ewan's 50ped_daniel jazz 5/50 (10%), no-dyn 5/50 (10%). Say whether
the merged suite clearly collides more. Contact clips (T043 overlay) to `ops/jazz/t047/clips/`; upload results + clips + full video.
Also add the git hash / md5 of every installed scenario so the formal run on other PCs can match it exactly.
