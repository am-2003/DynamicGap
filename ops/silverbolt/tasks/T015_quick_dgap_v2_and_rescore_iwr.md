# T015: QUICK results for Aditya (he is waiting): DynamicGap on il_crowd_v2 50/75 peds + same scoring for IWR

Approved by Aditya ("i need results so i know how to proceed"). Speed matters: keep it short, report as soon as done.
Rules: one sim at a time; don't delete files.

1. Sub-suite `il_crowd_v2_lowdens.yaml` (in the suites dir): only the 4 stages
   il_crowd_v2_050p_scatter_0, _050p_scatter_1, _075p_scatter_0, _075p_scatter_1, copied unchanged from il_crowd_v2.yaml.
2. Run PLAIN DynamicGap on it (no man_gap, no model), ped_vmax 0.25, recording the session (record_data, so il_bags
   can read odom + /pedsim_simulator/pedsim_agents_data + episode events), detached, data under /root/il_data/dgap_crowd_v2_lowdens/.
   No video needed. Watch it; if the sim dies, note the stage, don't restart.
3. Score with distance-based contact, 0.55 m robot-to-ped centre distance, contacts separated by >0.5 s — adapt
   `ops/jazz/dgap_crowd_v1/score_positions.py` in this repo (it reads only odom + pedsim agents + episode events; keep it
   to those topics so it is fast). Per stage: outcome (goal/timeout/crash), time to goal, contacts, contact time,
   closest ped, collision-free (goal AND 0 contacts).
4. Score IWR's existing v2 sessions (/root/il_data/iwr_crowd_v2/, from T014) with the SAME script for these same 4 stages
   (and the other v2 stages too if quick), so the two are directly comparable.
5. Report one table: stage | DynamicGap: outcome, time, contacts, closest, collision-free | IWR: same. Plus sim speed.
