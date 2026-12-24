# T048 (jazz): prune the 25-stage suite to the hard stages (target 50–60%+ contact episodes); no sim

Aditya: "do better than 30%, aim for 50–60% or more; identify the environments which are too easy and remove them."
Analysis + scenario files only (no sim). Wait for silverbolt's T037 report: if `ops/silverbolt/done/T037_*.md` isn't there,
`git pull` every 5 min for up to 2 h, then go on with what exists and say so. No deletions; scripts in `ops/jazz/t048/`.

1. **Per-stage evidence, pooled over every run of the identical scenario file (same md5) on jazz/silverbolt with today's setup**
   (static-map GP, ff 0, VMAX 0.25): T047 (jazz), T037 (silverbolt), T046, T045, T036, T035, T043/T044/T032 (best_case v5).
   Table: stage, source, episodes, contact episodes, rate, min distance, timeouts, mean RTF of its episodes.
2. **Remove** every stage with pooled contact-episode rate < 40%, and any with 0 contacts in ≥ 5 episodes (e.g. T046 stages 4, 7;
   summer canon scenarios had 0/15). Keep stages ≥ 50%.
3. **Harden** stages between 30–50% once, by making a variant of the same situation (same collision type/geometry): more peds on
   the robot's route near where its contacts happened, or the contacting ped's timing shifted so it reaches the robot's line when
   the robot does, or a crossing stream made denser. Keep fg3 (goal ≥ 3 m clear) and robot ≥ 1 m from peds at spawn. Name `<stage>_h1.json`.
4. If fewer than 12 stages remain, add hardened variants of the best stages (≥ 60%: e.g. Dean v7 nogroups, col_headon_v6_1,
   amended stages 9/10) with different seeds/mirrored geometry, until 12–16 stages.
5. Write `hard_1224.yaml` (3 episodes per stage, each stage's own timeout), plus `hard_1224_part_jazz.yaml` and
   `hard_1224_part_silverbolt.yaml` splitting the stages so both parts take about the same sim time. Header comment: what each stage is,
   source, pooled evidence, and what was removed and why. Copy everything (suite, part files, new jsons, md5 list) to `ops/jazz/t048/`
   and upload to `gtonedrive:amended_v6v11_1224/hard_1224/`.
Report (short): removed stages with their rates, hardened/added stages, the expected suite contact rate from the pooled evidence.
