# T040 (silverbolt, re-queued T038 so T039 could run first): confirmation pass of hard_1224 (silverbolt's part), DynamicGap, 3 episodes per stage

Aditya authorised this. Wait for jazz's T048 (pruned suite): if `ops/jazz/done/T048_prune_harden_suite.md` isn't in your clone,
`git pull` every 5 min for up to 3 h; if it never appears, report needs-human. Then install with `cp -n` from `ops/jazz/t048/`
(check md5s against its list): the new scenario files and `hard_1224_part_silverbolt.yaml`. One sim at a time; no deletions.
Run it with the same setup as T046/T037 (static-map GP, ff 0, VMAX 0.25, projop off, shadow labels, recorded, mbf watchdog);
**log the RTF per episode**. Score with `score_t038.py` (run `silverbolt_hard_1224`), contact clips, upload results + clips + video to
`gtonedrive:amended_v6v11_1224/hard_1224/silverbolt/`. Report (short): per-stage contact eps /3, contacts, min distance, goals/timeouts,
RTF, and this part's overall contact-episode rate. If the other PC's report for its part is already in its done folder, also give
the combined rate for the whole hard_1224 suite.
