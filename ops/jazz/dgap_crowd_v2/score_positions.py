# Distance-based contact scoring for the plain-DynamicGap il_crowd_v2 run (T019, copy of the T017 script).
# Same method as /root/il_data/dgap_baseline_kept_v2/score_positions.py (0.55 m centre distance = contact,
# contacts separated by >0.5 s), plus per-stage peds/layout, wall-vs-sim speed, stuck peds and spawn checks.
import sys,glob,math,csv,ast,bisect,collections
sys.path.insert(0,"/root/arena_ws/src/planners/dynamic_gap/il_tools")
import il_bags
R="/root/il_data/dgap_crowd_v2/"; d=glob.glob(R+"il_gap_selection/dgap_*")[0]
ev=il_bags.load_episode_events(d); sp=il_bags.episode_spans(ev); info={int(e["episode"]):e for e in ev if e.get("event")=="reset"}
# wall/sim time per episode from episodes.csv (reset rows)
er=[r for r in csv.DictReader(open(d+"/episodes.csv")) if r["event"]=="reset"]
odom,peds,scan,cmd=[],[],[],[]
for topic,m,t in il_bags.read_messages(d,["/rto/odom","/pedsim_simulator/pedsim_agents_data","/rto/scan","/rto/cmd_vel"]):
    t=t.to_sec()
    if topic.endswith("odom"): p=m.pose.pose.position; v=m.twist.twist.linear; odom.append((t,p.x,p.y,math.hypot(v.x,v.y)))
    elif topic.endswith("data"): peds.append((t,[(a.id if hasattr(a,"id") else i,a.pose.position.x,a.pose.position.y) for i,a in enumerate(m.agent_states)]))
    elif topic.endswith("scan"):
        r=[x for x in m.ranges if math.isfinite(x) and x>0]; scan.append((t,min(r) if r else 9))
    else: cmd.append(t)
ot=[o[0] for o in odom]
rows=[]
for e,(a,b) in sorted(sp.items()):
    if b is None: b=ot[-1]
    st=info[e]["stage"]; parts=st.split("_"); npeds=int(parts[3][:-1]); layout=parts[4]
    goal=ast.literal_eval(info[e]["goal"]); T=float(info[e]["timeout"]); D=[]; nmax=0; first=None; lastP=None; spawn_min=None
    for t,P in peds:
        if a+0.3<=t<b-0.02 and P:
            i=bisect.bisect_right(ot,t)-1; o=odom[i]
            c=min(math.hypot(x-o[1],y-o[2]) for _,x,y in P); D.append((t-a,c,o[3]))
            nmax=max(nmax,len(P))
            if first is None: first={k:(x,y) for k,x,y in P}; spawn_min=c
            lastP={k:(x,y) for k,x,y in P}
    runs=[];last=-9
    for t,c,v in D:
        if c<=0.55:
            if t-last>0.5: runs.append([t,t,c,v])
            else: runs[-1][1]=t; runs[-1][2]=min(runs[-1][2],c)
            last=t
    stuck=sum(1 for k in first if k in lastP and math.hypot(lastP[k][0]-first[k][0],lastP[k][1]-first[k][1])<0.5)
    pp=[(x,y) for x,y in first.values()]
    overl=sum(1 for i in range(len(pp)) for j in range(i+1,len(pp)) if math.hypot(pp[i][0]-pp[j][0],pp[i][1]-pp[j][1])<0.4)
    S=[s for t,s in scan if a+0.3<=t<b-0.02]
    O=[o for o in odom if a+0.3<=o[0]<b-0.02]; gd=math.hypot(O[-1][1]-goal[0],O[-1][2]-goal[1]); dur=b-a
    ct=[t for t in cmd if a<=t<b]; stall=max([y-x for x,y in zip([a]+ct,ct+[b])])
    res="GOAL" if gd<=1.1 else "TIMEOUT" if dur>=T-.6 else "ABORTED"
    # sim vs wall: from this reset to the next reset in episodes.csv
    k=[j for j,r in enumerate(er) if int(r["episode"])==e][0]
    if k+1<len(er): ws=float(er[k+1]["wall_time"])-float(er[k]["wall_time"]); ss=float(er[k+1]["sim_time"])-float(er[k]["sim_time"])
    else: ws=ss=float("nan")
    wb=[float(r["wall_time"]) for r in csv.DictReader(open(d+"/episodes.csv")) if r["event"]=="begin" and int(r["episode"])==e+1]
    w0=float(er[k]["wall_time"]); w1=wb[0] if wb else float("nan")
    rows.append(dict(episode=e,stage=st,peds=npeds,peds_in_sim=nmax,layout=layout,result=res,duration_s=round(dur,1),goal_dist_m=round(gd,2),
        contacts=len(runs),contact_s=round(sum(r[1]-r[0] for r in runs),2),first_contact_s=round(runs[0][0],1) if runs else "",
        min_ped_m=round(min(c for _,c,_ in D),3),min_scan_m=round(min(S),3),cmd_gap_s=round(stall,2),
        cf_success=res=="GOAL" and not runs,spawn_min_ped_m=round(spawn_min,2),peds_stuck=stuck,spawn_pairs_lt_0p4m=overl,
        wall_s=round(ws,1),sim_s=round(ss,1),rtf=round(ss/ws,2) if ws==ws and ws>0 else "",wall_start=round(w0,3),wall_end=round(w1,3)))
w=csv.DictWriter(open(R+"metrics_positions.csv","w"),fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(*rows[0].keys())
for r in rows: print(*r.values())
c=collections.defaultdict(lambda:[0,0])
for r in rows: c[r["peds"]][0]+=r["cf_success"]; c[r["peds"]][1]+=1
for n in sorted(c): print("peds",n,"collision-free successes",c[n][0],"of",c[n][1])
