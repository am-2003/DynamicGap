# T003: parity check again with the fixed script (read-only)
Status: done
When: 2026-12-13 15:52 on silverbolt

## Done
- `cp ops/parity_check.sh ~/il_share/parity_check.sh` — the fixed version (scenario lookup now
  `find "$W" -name "$f.json" -path "*scenarios*"`, whole tree instead of one folder).
- `docker exec il_aditya bash /root/share/parity_check.sh > ops/silverbolt/parity.txt 2>&1` (exit 0).
- Appended the `## host` section exactly as in T000 (host_hostname/date, `docker images` il-arena,
  `docker inspect il_aditya` image+runtime, `nvidia-smi -L`).
- Preserved T000's output first (never-overwrite rule): copied old `parity.txt` to
  `ops/silverbolt/_discarded/parity_T000.txt`. Nothing on the machine was changed.

## Results
- **All 14 scenarios now found** (T000 found only 1). All 14 names resolve under one folder:
  `arena/simulation-setup/worlds/gru_learn/scenarios/`:
  - 0_50ped_middle_start_v2 9130ec4356, v3 72ca94e008, v4 ef8b2e5fd6, v6 8f30074d33,
    v7 d96a9791c7, v8 cc10ef6636, v10 f074922b0e
  - smartgap_scenario1 fcacbc899c, 3 0f4d82ce82, 5 49f3da5ff0, 6 61f878e770, 7 fbfe76212d,
    8 69033940a3, 11 fdd79328b2
- **smartgap_scenario1 also exists in 4 other world folders**, all md5 `ba1e29401b`:
  `worlds/map_empty/`, `worlds/map_empty_20_ped/`, `worlds/map_empty_modified/`,
  `worlds/map_empty_training_vel_gru/` scenarios/. (These are the copies T000's one-folder search hit.)

## Changed vs T000
- **Only the scenario section changed** — that is exactly the fixed-script effect. Diff of the whole
  file (ignoring the host/top date lines) shows the scenario block as the sole difference; repos,
  key settings, dgap params, robot yamls, eval suite md5 (c501bf74e1), models, python/ros, and host
  section are all identical to T000.
- T000 reported 13 of 14 scenarios "missing" and only `smartgap_scenario1 = ba1e29401b`. With the
  fix, all 14 are present in `gru_learn/scenarios/`.
- **Worth flagging:** in `gru_learn/` smartgap_scenario1 hashes `fcacbc899c`, whereas the copies in
  the four `map_empty*` folders hash `ba1e29401b` — i.e. the gru_learn copy differs in content from
  the map_empty copies. The eval suite should be confirmed to point at the intended folder
  (`gru_learn` appears to be the one holding the full 14-scenario set).

## Problems / needs
- None. Read-only task; nothing fixed or changed. Line-by-line compare against jazz still pending a
  human/next task — this captures silverbolt's corrected fingerprint only.
