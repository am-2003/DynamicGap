# T020b: finish scoring the DynamicGap run on il_crowd_v1 (read-only, no sims)

T017's run finished all 16 stages (bags in /root/il_data/dgap_crowd_v1/, 3 files, 6 GB) but the agent was cut off while
score_positions.py was still running. Do NOT start or stop any sim.
1. Check whether score_positions.py left any output in /root/il_data/dgap_crowd_v1/. If complete, use it.
2. Otherwise run it again in the background (nohup, log to /root/il_data/dgap_crowd_v1/score.log) and poll with short
   sleeps (<= 5 min each); it took > 15 min last time on 6 GB. If it can be sped up safely (e.g. reading only
   /pedsim_simulator/simulated_agents, odom and the episode markers), do that.
3. Report T017's table: per stage outcome, time to goal, contacts (0.55 m), contact time, closest ped, collision-free;
   per ped count collision-free counts; sim speed per ped count (sim s per wall s, from the bag times).
