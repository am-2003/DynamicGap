# T030: export best_case_MGS_scenarios_1221 for Sai (files only, no sims; don't touch the running sim)

1. Wait until /root/arena_ws/.../suites/best_case_MGS_scenarios_1221.yaml contains il_eval_v11_50ped_bottom_left (Aditya is adding it;
   poll every 2 min, up to 30 min). Expected 10 stages × 5 episodes = 50 (Aditya dropped il_crowd_v4b_030p_route_scatter_1).
2. Copy the suite and every scenario JSON it uses to ~/ops_dynamicgap/ops/jazz/best_case_MGS_scenarios_1221/ (suite + scenarios/).
   md5-check each copy. Add README.md: stage list (name, peds, layout, timeout), ped speed 0.25, non-compliant peds = Abdel's change
   (libpedsim ped_agent.cpp line ~557 fallback 0.3 -> 0.0, then catkin build pedsim_ros; see ops/jazz/NONCOMPLIANCE.md), and install
   steps for a docker container (suite -> arena_bringup/configs/benchmark/suites/, JSONs -> simulation-setup/worlds/gru_learn/scenarios/).
3. Report the file list.
