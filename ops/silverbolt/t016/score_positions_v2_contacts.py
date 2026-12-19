# T016 (silverbolt): T015 scorer unchanged + a per-contact list (<out_csv> with _contacts.csv). Original header:
# T015 (silverbolt): distance-based contact scoring, adapted from ops/jazz/dgap_crowd_v1/score_positions.py.
# Same method: contact = robot-to-ped centre distance <= 0.55 m, contacts separated by > 0.5 s, samples from
# reset+0.3 s to episode end-0.02 s, GOAL if final odom within 1.1 m of goal, TIMEOUT if duration >= timeout-0.6.
# Reads ONLY /rto/odom, /pedsim_simulator/pedsim_agents_data and episodes.csv (no scan/cmd_vel), so it is faster.
# usage: python3 score_positions_v2.py <session_dir> <out_csv> [stage_substring ...]
import sys,math,csv,ast,bisect
sys.path.insert(0,"/root/arena_ws/src/planners/dynamic_gap/il_tools")
import il_bags
d,out=sys.argv[1],sys.argv[2]; only=sys.argv[3:]
ev=il_bags.load_episode_events(d); sp=il_bags.episode_spans(ev); info={int(e["episode"]):e for e in ev if e.get("event")=="reset"}
er=[r for r in ev if r["event"]=="reset"]
odom,peds=[],[]
for topic,m,t in il_bags.read_messages(d,["/rto/odom","/pedsim_simulator/pedsim_agents_data"]):
    t=t.to_sec()
    if topic.endswith("odom"): p=m.pose.pose.position; odom.append((t,p.x,p.y))
    else: peds.append((t,[(a.pose.position.x,a.pose.position.y) for a in m.agent_states]))
ot=[o[0] for o in odom]
rows=[];CL=[]
for e,(a,b) in sorted(sp.items()):
    st=info[e]["stage"]
    if only and not any(s in st for s in only): continue
    cut=b is None
    if cut: b=ot[-1]
    goal=ast.literal_eval(info[e]["goal"]); T=float(info[e]["timeout"]); D=[]; nmax=0
    for t,P in peds:
        if a+0.3<=t<b-0.02 and P:
            i=bisect.bisect_right(ot,t)-1; o=odom[i]
            D.append((t-a,min(math.hypot(x-o[1],y-o[2]) for x,y in P))); nmax=max(nmax,len(P))
    runs=[];last=-9
    for t,c in D:
        if c<=0.55:
            if t-last>0.5: runs.append([t,t,c,t+a])
            else: runs[-1][1]=t; runs[-1][2]=min(runs[-1][2],c)
            last=t
    O=[o for o in odom if a+0.3<=o[0]<b-0.02]; gd=math.hypot(O[-1][1]-goal[0],O[-1][2]-goal[1]); dur=b-a
    res="GOAL" if gd<=1.1 else "TIMEOUT" if dur>=T-.6 else ("CUT_OFF" if cut else "ABORTED")
    k=[j for j,r in enumerate(er) if int(r["episode"])==e][0]
    if k+1<len(er): ws=float(er[k+1]["wall_time"])-float(er[k]["wall_time"]); ss=float(er[k+1]["sim_time"])-float(er[k]["sim_time"])
    else: ws=ss=float("nan")
    CL.append((e,st,runs))
    rows.append(dict(episode=e,stage=st,peds_in_sim=nmax,result=res,duration_s=round(dur,1),goal_dist_m=round(gd,2),
        contacts=len(runs),contact_s=round(sum(r[1]-r[0] for r in runs),2),first_contact_s=round(runs[0][0],1) if runs else "",
        min_ped_m=round(min(c for _,c in D),3),cf_success=res=="GOAL" and not runs,
        wall_s=round(ws,1),sim_s=round(ss,1),rtf=round(ss/ws,2) if ws==ws and ws>0 else ""))
C=[dict(session=d,episode=e_,stage=s_,contact=i+1,t_in_episode_s=round(r[0],2),sim_time_s=round(r[3],2),length_s=round(r[1]-r[0],2),min_m=round(r[2],3)) for e_,s_,R in CL for i,r in enumerate(R)]
cw=csv.DictWriter(open(out.replace('.csv','_contacts.csv'),'w'),fieldnames=['session','episode','stage','contact','t_in_episode_s','sim_time_s','length_s','min_m']); cw.writeheader(); cw.writerows(C)
w=csv.DictWriter(open(out,"w"),fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(*rows[0].keys())
for r in rows: print(*r.values())
