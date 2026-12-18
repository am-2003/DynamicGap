# T019 video deliverables from /root/il_data/dgap_crowd_v2/video/screen.mkv and metrics_positions.csv.
# Labelled H.264 mp4 (CRF 26, veryfast, 1280 wide), one mid-episode still per stage (960 wide JPEG),
# and highlight.mp4 (720 wide, <8 MB) around the most crowded collision (else the closest pass).
import csv,subprocess,os,sys
R="/root/il_data/dgap_crowd_v2/"; V=R+"video/"; OUT=sys.argv[1]; OPS=sys.argv[2]
os.makedirs(OUT,exist_ok=True); os.makedirs(OPS,exist_ok=True)
t0=float(open(V+"video_start_wall.txt").read())
rows=list(csv.DictReader(open(R+"metrics_positions.csv")))
dur=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",V+"screen.mkv"]).decode())
F="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def lab(r):
    res=r["result"]+(" (collision-free)" if r["cf_success"]=="True" else f", {r['contacts']} contact(s)" if int(r["contacts"]) else "")
    return f"{r['stage']}  |  {r['peds']} peds  |  {res}"
dt=[]
for r in rows:
    a=float(r["wall_start"])-t0; b=float(r["wall_end"])-t0 if r["wall_end"]!="nan" else dur
    r["va"],r["vb"]=a,b
    tf=V+f"label_{r['episode']}.txt"; open(tf,"w").write(lab(r))
    dt.append(f"drawtext=fontfile={F}:textfile={tf}:enable='between(t,{a:.2f},{b:.2f})':x=20:y=20:fontsize=26:fontcolor=white:box=1:boxcolor=black@0.65:boxborderw=10")
vf=",".join(dt)+",scale=1280:-2"
subprocess.check_call(["ffmpeg","-y","-loglevel","error","-i",V+"screen.mkv","-vf",vf,"-c:v","libx264","-preset","veryfast","-crf","26","-pix_fmt","yuv420p","-movflags","+faststart",OUT+"dgap_crowd_v2.mp4"])
for r in rows:
    m=(r["va"]+r["vb"])/2
    subprocess.check_call(["ffmpeg","-y","-loglevel","error","-ss",f"{m:.2f}","-i",OUT+"dgap_crowd_v2.mp4","-frames:v","1","-vf","scale=960:-2","-q:v","3",OPS+f"{r['stage']}.jpg"])
# highlight: most peds among stages with contacts (first contact), else the stage with the closest pass (its middle)
col=[r for r in rows if int(r["contacts"])>0]
if col: h=max(col,key=lambda r:(int(r["peds"]),-float(r["min_ped_m"]))); c=h["va"]+float(h["first_contact_s"])/(float(h["rtf"]) if h["rtf"] else 1.0); why="first contact (sim s scaled by the stage RTF)"
else: h=min(rows,key=lambda r:float(r["min_ped_m"])); c=(h["va"]+h["vb"])/2; why="no collision anywhere; closest-pass stage, mid-episode"
s=max(0,min(c-12,dur-25)); L=min(25,dur-s)
subprocess.check_call(["ffmpeg","-y","-loglevel","error","-ss",f"{s:.2f}","-t",f"{L:.2f}","-i",OUT+"dgap_crowd_v2.mp4","-vf","scale=720:-2","-c:v","libx264","-preset","veryfast","-crf","28","-an","-movflags","+faststart",OPS+"highlight.mp4"])
print("highlight:",h["stage"],why,f"video t={s:.1f}..{s+L:.1f}s")
for r in rows: print(r["stage"],f"video {r['va']:.1f}-{r['vb']:.1f}s")
