# T041 (silverbolt): formal test part A, 60 episodes (silverbolt's share of stages 1–5)

Aditya authorised the formal test: DynamicGap on the final 10-stage suite, 250 episodes, 125 on jazz and 125 on silverbolt; every stage gets
25 episodes split across both PCs. Each PC runs its share as two tasks (A: stages 1–5, B: stages 6–10) so no task exceeds the 3 h agent limit.
Stages (scenario files already installed by T049/T040; check md5s against `ops/jazz/t048/hard_1224_scenarios.md5`; copy any missing ones from
`ops/jazz/t048/scenarios/` with `cp -n`), each stage's own timeout from `ops/jazz/t048/hard_1224.yaml`:
1. `dean_clusters_6x4_tight_sp0.65_v7_nogroups`
2. `dean_clusters_6x4_tight_sp0.65_v7_nogroups_m1`
3. `col_headon_v6_1`
4. `amended_1224_10_boxedin_bc4v3bc8`
5. `amended_1224_9_pinned_v4bc7`
6. `amended_1224_5_nwstream_v11`
7. `amended_1224_8_crossstream_v4bc7`
8. `col_samedir_v11_1`
9. `amended_1224_10_boxedin_bc4v3bc8_m1`
10. `amended_1224_9_pinned_v4bc7_m1`

Setup exactly as T049/T040 (static-map global planner md5 1a4b11d6…, ff 0, VMAX 0.25, projop off, shadow labels, recorded, mbf watchdog).
**If move_base_flex crashes, the watchdog stops the run: re-run only the remaining episodes as a second run (as silverbolt T037 did)**, drop the
cut-off episode, and say how many. Log RTF per episode. Score with `score_t038.py`. Contact clips are not needed (too many); the full labelled
video is enough. Upload results + full video to `gtonedrive:amended_v6v11_1224/final10_formal/<pc>/`.
Report (short): per stage: episodes, contact episodes, contacts, min distance, goals/timeouts, median RTF; this task's overall contact-episode
rate. One sim at a time; no deletions.

**Wait first:** Aditya wants the stitched video before the formal runs. If `ops/jazz/done/T050_final10_stitched_video.md` isn't in your clone, `git pull` every 5 min for up to 1.5 h; then start regardless and say so.

**This task:** suite `final10_formal_silverbolt_A.yaml` (refuse to overwrite), run name `silverbolt_final10_A`, data root `/root/il_data/final10_silverbolt_A`:
- `dean_clusters_6x4_tight_sp0.65_v7_nogroups`: 12 episodes
- `dean_clusters_6x4_tight_sp0.65_v7_nogroups_m1`: 12 episodes
- `col_headon_v6_1`: 12 episodes
- `amended_1224_10_boxedin_bc4v3bc8`: 12 episodes
- `amended_1224_9_pinned_v4bc7`: 12 episodes
