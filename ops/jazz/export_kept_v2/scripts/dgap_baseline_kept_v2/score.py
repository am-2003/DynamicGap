import sys,glob,yaml,collections
sys.path.insert(0,"/root/arena_ws/src/planners/dynamic_gap/il_tools")
import il_eval
R="/root/il_data/dgap_baseline_kept_v2/"
d=glob.glob(R+"il_gap_selection/dgap_*")[0]
st=yaml.safe_load(open("/root/arena_ws/src/arena/arena-rosnav/arena_bringup/configs/benchmark/suites/il_kept_v2.yaml"))["stages"]
for s in st: s["episodes"]=3
rows=il_eval.episode_metrics(d,st); il_eval.write_csv(rows,R+"metrics.csv")
print(len(rows),il_eval.summary(rows))
for r in rows: print(r["episode"],r["stage"],"V" if r["valid"] else "INVALID",r["result"],"COLL" if r["collision"] else "-",r["contacts"],r["contact_time_s"],"scan",r["min_scan_m"],"ped",r["min_ped_dist_m"],"t",r["duration_s"],"gd",r["final_goal_distance_m"],"stall",r["planner_stall_s"],"mdl",r["model_ticks"])
