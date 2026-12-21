# T024: build + install best_case_MGS_candidates_1221.yaml (files only, no sims)

Aditya will run a refine pass (k/n) on it himself to pick 10 for Abdel's best_case_MGS_scenarios_1221.
Do NOT start or stop any sim. Don't delete files. No shelves / static obstacles in any stage.

1. Start from https://raw.githubusercontent.com/am-2003/DynamicGap/0c2f019/il_tools/snapshot_envs/suites/best_case_MGS_candidates_1221.yaml
   (20 shelf-free snapshot stages). Check all 20 scenario JSONs exist in the container's scenarios dir and md5-match the repo copies
   (il_tools/snapshot_envs/scenarios/ at 0c2f019); copy missing ones from the repo.
2. **Must include "50ped scenario 11"** (Abdel: "I'm guessing the V11 scenario would be good"; Ewan's MGS video used 50-ped envs).
   Find it: scenario files / suite stages with both "50ped" and "11" in the name (e.g. a 0_50ped_..._v11 training-style scenario, and the
   eval stage il_eval_sg11_50ped). List every match with: file, suite(s) it appears in, map, peds, static obstacle count, timeout.
   Add the 50ped v11 scenario (open map, no static obstacles) as a stage; if both a v11 and sg11 exist and both are shelf-free, add both.
   If its map has shelves, say so and add it anyway but flag it in the header comment.
3. Also add these generated open-space stages (scenario JSONs already in the container from T016/T018):
   il_crowd_v1_050p_cross_0, il_crowd_v1_050p_mixed_0, il_crowd_v2_075p_scatter_1.
4. To keep 20 stages total, drop from the end of the list (lowest ranked first): il_snapshots_v2_13, _12, _15, _17, _18 as needed.
5. Timeout 40 s for snapshot stages; keep the generated and v11 stages' own timeouts but cap at 90 s. 1 episode each. Order: all 50-ped first,
   then the 75-ped one (RViz stale circles when the count drops). Header comment listing what's in it and why.
6. Write it to the container suites dir as best_case_MGS_candidates_1221.yaml (move an existing one to /root/il_data/to_be_deleted first),
   and a copy to ~/ops_dynamicgap/ops/jazz/best_case/ together with any scenario JSON not already in the repo (v11, crowd ones).
7. Check `rosrun dynamic_gap il_keep --help` works and the k/n RViz patch is built.
8. Report: final stage list (name, source, peds, timeout), the v11 findings, and the exact commands for Aditya
   (launch with man_gap:=true detached, il_keep --loop, stop).
