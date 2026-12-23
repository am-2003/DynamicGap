# T039: re-render the T038 contact clips with candidate trajectories + softmax %, environment and machine

Aditya wants each clip to show, like Anthony's RViz visual (softmax percentage per trajectory, score in brackets):
1. **Every candidate trajectory** DynamicGap considered at each planning tick (from the recorded per-scan candidates in the
   session bag, il_bags / schema 5 topics), drawn as thin lines, the one DynamicGap actually followed thicker.
2. **Softmax % per candidate**, label "NN% (score)" at the trajectory end, as in Anthony's visual. These runs are DynamicGap,
   so the scores come from scoring the recorded candidates offline with the base BC model
   `/root/il_data/models/aditya_ewan_r0_retrain_seed2/gap_scorer.json`, using the same feature code the planner/training
   uses (il_model.py / il_build_dataset; softmax over the feasible candidates of the tick). Also show which candidate the
   model would pick vs DynamicGap's pick. Put a small legend: "% = base BC softmax (not driving); thick = DynamicGap's pick".
   If Anthony's code is findable (any branch of ivaROS/DynamicGap or a share folder mentioning softmax percentages), match its
   formula and say so.
3. **Overlay text**: machine (jazz / sunstreaker), run (pedsim force factor 0 real / 0 -> 0.3), environment
   (e.g. "50ped_daniel v6 = 0_50ped_middle_start_v6"), episode, sim time, min ped distance, robot speed.
If the sunstreaker bags (Dec 3 dynamic_gap) lack the candidate topics or can't be featurized, render those clips with
trajectories omitted and say so per clip. Save as `ops/jazz/ewan_analysis/clips_v2/` (keep T038's clips), same size limits,
upload to `gtonedrive:ewan_replicate_1222/analysis/clips_v2/`. Run after T038. Start no sim, delete nothing.
