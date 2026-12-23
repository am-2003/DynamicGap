# T036: Ewan replication, 50ped_daniel only (follow-up to T035)

Abdel: ignore airport_lanes, focus on 50ped_daniel (Ewan: DG 250 attempts = 10 variants x 25, collision 29.6% at force
factor 0.3, 37.6% at "0.0"). Found on sunstreaker: 50ped_daniel = suite `50ped_daniel_0-9.yaml`, stages
`gru_learn_scenario_0..9`, map gru_learn, files `gru_learn/scenarios/0.json` .. `9.json` (stage key config.SCENARIO.file).
Sunstreaker runs the same 10 stages x 5 episodes. Aditya authorised this task.

1. Read T035's report. If T035's run is still going and includes these 10 stages, let it finish; don't start another sim.
2. If T035 did not run exactly these 10 files: check jazz has `gru_learn/scenarios/0.json`..`9.json` and their md5s (report them;
   Aditya will compare with sunstreaker). Make `ewan_daniel_1222.yaml` = the 10 `gru_learn_scenario_*` stages of
   `50ped_daniel_0-9.yaml` with `episodes: 5` (refuse to overwrite), and once nothing runs, start it the T035 way
   (`il_data_root:=/root/il_data/ewan_daniel_1222`). Watch ~10 min, report ETA.
3. When a run with these stages has finished, score only the 50ped_daniel stages: per stage and total, episodes, collision
   episodes (ped centre within 0.55 m), goals, timeouts; collision rate vs Ewan's 29.6% / 37.6%.
Note in the report: jazz has the T029 patch (force factor 0.0 is really 0.0), sunstreaker does not (0.0 becomes 0.3, as in
Ewan's June code). Both have holonomic: true (Ewan had false). Delete nothing.
