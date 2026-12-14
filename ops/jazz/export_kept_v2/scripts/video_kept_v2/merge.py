import csv,glob,subprocess,os,sys
B="/root/il_data/video_kept_v2/"; W=B+"work/"; os.makedirs(W,exist_ok=True)
font=[f for f in glob.glob("/usr/share/fonts/truetype/*/*.ttf") if f.endswith(("DejaVuSans-Bold.ttf","LiberationSans-Bold.ttf"))][0]
logend={"dgap":1797227355.961,"mgs":1797227791.291}
def load(k):
    ev=list(csv.DictReader(open(glob.glob(B+k+"/il_gap_selection/dgap_*/episodes.csv")[0]))); t0=float(open(B+k+"/video_start_wall.txt").read())
    m={int(r["episode"]):r for r in csv.DictReader(open(B+k+"/metrics_positions.csv"))}; out=[]
    R={int(e["episode"]):e for e in ev if e["event"]=="reset"}; G={int(e["episode"]):e for e in ev if e["event"]=="begin"}
    for e in sorted(R):
        a=float(R[e]["wall_time"]); sim=float(m[e]["duration_s"]); b=float(G[e+1]["wall_time"]) if e+1 in G else logend[k]-.4
        out.append(dict(stage=R[e]["stage"],a=a-t0,wall=b-a,sim=sim,m=m[e]))
    return out
D,M=load("dgap"),load("mgs"); assert len(D)==len(M)==14 and [x["stage"] for x in D]==[x["stage"] for x in M]
def outcome(m):
    c=int(m["contacts"])>0; s=("Goal reached in %.1f s"%float(m["duration_s"])) if m["result"]=="GOAL" else "Timed out (25 s)"
    return (s+(", pedestrian collision" if c else "")), ("0xf0a050" if c else "0x7fd08a" if m["result"]=="GOAL" else "0xf07070")
only=int(sys.argv[1]) if len(sys.argv)>1 else None; parts=[]
for i,(d,m) in enumerate(zip(D,M)):
    print(i+1,d["stage"],"dgap wall/sim %.1f/%.1f"%(d["wall"],d["sim"]),"mgs %.1f/%.1f"%(m["wall"],m["sim"]))
    if only is not None and i!=only: continue
    L=max(d["sim"],m["sim"])+2.0; nm=d["stage"].replace("il_snapshots_v2_","Snapshot ").replace("il_dgap_fail_v2_","DynamicGap failure ")
    T=lambda x,y,s,t,c,en="1":"drawtext=fontfile=%s:text='%s':fontsize=%d:fontcolor=%s:x=%s:y=%s:enable='%s'"%(font,t,s,c,x,y,en)
    def side(n,x,lab):
        o,c=outcome(x["m"]); f=x["sim"]/x["wall"]
        return "[%d:v]setpts=(PTS-STARTPTS)*%.6f,fps=30,crop=1176:868:89:89,scale=950:700,tpad=stop_mode=clone:stop_duration=40,trim=duration=%.3f,setpts=PTS-STARTPTS,pad=960:900:5:120:color=0x1c2430,%s,%s[v%d]"%(n,f,L,T("(w-tw)/2","66",34,lab,"white"),T("(w-tw)/2","842",30,o,c,"gte(t\\,%.2f)"%x["sim"]),n)
    fc=side(0,d,"DynamicGap")+";"+side(1,m,"Manual gap selection (MGS)")+";[v0][v1]hstack,"+T("(w-tw)/2","18",28,"%d of 14   %s"%(i+1,nm),"0xb8c4d4")+"[v]"
    out=W+"s%02d.mp4"%(i+1)
    subprocess.check_call(["ffmpeg","-y","-loglevel","error","-ss","%.3f"%d["a"],"-t","%.3f"%d["wall"],"-i",B+"dgap/screen.mkv","-ss","%.3f"%m["a"],"-t","%.3f"%m["wall"],"-i",B+"mgs/screen.mkv","-filter_complex",fc,"-map","[v]","-r","30","-c:v","libx264","-preset","medium","-crf","21","-pix_fmt","yuv420p",out]); parts.append(out)
if only is None:
    open(W+"list.txt","w").write("".join("file '%s'\n"%p for p in parts))
    subprocess.check_call(["ffmpeg","-y","-loglevel","error","-f","concat","-safe","0","-i",W+"list.txt","-c","copy","-movflags","+faststart",B+"DynamicGap_vs_MGS_14_scenarios.mp4"])
