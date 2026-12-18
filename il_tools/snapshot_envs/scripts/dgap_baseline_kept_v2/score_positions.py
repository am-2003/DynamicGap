import sys,glob,math,csv,ast,bisect,yaml
sys.path.insert(0,"/root/arena_ws/src/planners/dynamic_gap/il_tools")
import il_bags
R="/root/il_data/dgap_baseline_kept_v2/"; d=glob.glob(R+"il_gap_selection/dgap_*")[0]
ev=il_bags.load_episode_events(d); sp=il_bags.episode_spans(ev); info={int(e["episode"]):e for e in ev if e.get("event")=="reset"}
odom,peds,scan,cmd=[],[],[],[]
for topic,m,t in il_bags.read_messages(d,["/rto/odom","/pedsim_simulator/pedsim_agents_data","/rto/scan","/rto/cmd_vel"]):
    t=t.to_sec()
    if topic.endswith("odom"): p=m.pose.pose.position; v=m.twist.twist.linear; odom.append((t,p.x,p.y,math.hypot(v.x,v.y)))
    elif topic.endswith("data"): peds.append((t,[(a.pose.position.x,a.pose.position.y) for a in m.agent_states]))
    elif topic.endswith("scan"):
        r=[x for x in m.ranges if math.isfinite(x) and x>0]; scan.append((t,min(r) if r else 9))
    else: cmd.append(t)
ot=[o[0] for o in odom]
rows=[]
for e,(a,b) in sorted(sp.items()):
    if b is None: b=ot[-1]
    goal=ast.literal_eval(info[e]["goal"]); T=float(info[e]["timeout"]); D=[]
    for t,P in peds:
        if a+0.3<=t<b-0.02 and P:
            i=bisect.bisect_right(ot,t)-1; o=odom[i]
            c=min(math.hypot(x-o[1],y-o[2]) for x,y in P); D.append((t-a,c,o[3]))
    runs=[];last=-9
    for t,c,v in D:
        if c<=0.55:
            if t-last>0.5: runs.append([t,t,c,v])
            else: runs[-1][1]=t; runs[-1][2]=min(runs[-1][2],c)
            last=t
    S=[s for t,s in scan if a+0.3<=t<b-0.02]
    O=[o for o in odom if a+0.3<=o[0]<b-0.02]; gd=math.hypot(O[-1][1]-goal[0],O[-1][2]-goal[1]); dur=b-a
    ct=[t for t in cmd if a<=t<b]; stall=max([y-x for x,y in zip([a]+ct,ct+[b])])
    res="GOAL" if gd<=1.1 else "TIMEOUT" if dur>=T-.6 else "ABORTED"
    rows.append(dict(episode=e,stage=info[e]["stage"],result=res,duration_s=round(dur,1),goal_dist_m=round(gd,2),contacts=len(runs),contact_s=round(sum(r[1]-r[0] for r in runs),2),first_contact_s=round(runs[0][0],1) if runs else "",speed_at_contact=round(runs[0][3],2) if runs else "",min_ped_m=round(min(c for _,c,_ in D),3),min_scan_m=round(min(S),3),scan_touch=min(S)<=0.25,cmd_gap_s=round(stall,2)))
w=csv.DictWriter(open(R+"metrics_positions.csv","w"),fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
for r in rows: print(*r.values())
n=len(rows); print("episodes",n,"goal",sum(r["result"]=="GOAL" for r in rows),"timeout",sum(r["result"]=="TIMEOUT" for r in rows),"contact eps",sum(r["contacts"]>0 for r in rows),"clean goal",sum(r["result"]=="GOAL" and not r["contacts"] for r in rows),"<=0.525:",sum(r["min_ped_m"]<=.525 for r in rows),"scan touch",sum(r["scan_touch"] for r in rows))
