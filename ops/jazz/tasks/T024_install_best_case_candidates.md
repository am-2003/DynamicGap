# T024: install best_case_MGS_candidates_1221.yaml (file copy only, no sims)

Aditya will run a refine pass on it himself. Do NOT start or stop any sim. Don't delete files.
1. Download https://raw.githubusercontent.com/am-2003/DynamicGap/0c2f019/il_tools/snapshot_envs/suites/best_case_MGS_candidates_1221.yaml
   into the container's suites dir (where il_kept_v2.yaml is). Refuse to overwrite if it exists.
2. Check all 20 scenario JSONs it names exist in the scenarios dir (where il_snapshots_v2_*.json are) and md5-match
   the repo copies in il_tools/snapshot_envs/scenarios/ on commit 0c2f019. Report missing/mismatched ones (copy missing ones from the repo).
3. Check `rosrun dynamic_gap il_keep --help` works and that the k/n RViz patch is built (as in the il_kept_v2 work).
4. Report: suite path, 20/20 scenarios OK, and the exact commands Aditya runs (launch with man_gap:=true detached, il_keep --loop, stop).
