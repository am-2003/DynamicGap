# T050 (jazz): stitched video of DynamicGap on the final 10-stage suite (no sim)

Aditya wants to see DynamicGap on the final 10 stages before the formal 250-run test. Video editing only: no sim, no deletions.
Final 10 stages (from hard_1224, the 4 `_h1` stages dropped): `dean_clusters_6x4_tight_sp0.65_v7_nogroups`, `..._nogroups_m1`,
`col_headon_v6_1`, `amended_1224_10_boxedin_bc4v3bc8`, `amended_1224_9_pinned_v4bc7`, `amended_1224_5_nwstream_v11`,
`amended_1224_8_crossstream_v4bc7`, `col_samedir_v11_1`, `amended_1224_10_boxedin_bc4v3bc8_m1`, `amended_1224_9_pinned_v4bc7_m1`.

Sources: your T049 full labelled video (`/root/il_data/t049_rec/`) for the jazz stages, and silverbolt T040's full labelled video from
OneDrive (`gtonedrive:amended_v6v11_1224/hard_1224/silverbolt/`, see `ops/silverbolt/done/T040_*.md`) for nwstream, samedir and the `_m1`
stages. For each stage take **one whole episode** (reset to end), preferring one with a contact (else the closest pass); per-episode
times from each run's episodes.csv / scored csv. Before each episode a 2.5 s title card: stage n/10, stage name, what it is (one line:
e.g. "Dean's v7: westbound clusters vs fast eastbound wall"), source, tonight's result for that stage (contact eps/3 on each PC), machine.
Keep the existing overlay (labels, purple plan, banner). Speed episodes up to 2× if longer than 45 s and say so on the card. End card:
"10 stages, 21/30 contact episodes in the test pass (70%); DynamicGap, static-map global planner, ped force factor 0, VMAX 0.25".
Output `final10_dg_stitched.mp4`, 1280 px wide, H.264 CRF 23 veryfast, **≤ 45 MB** (lower CRF/scale if needed). Commit it into
`ops/jazz/t050/` (so it reaches Aditya through the ops branch) and upload to `gtonedrive:amended_v6v11_1224/final10/`. Report: the
episode used per stage (PC, episode, contact?, length) and the file size.
