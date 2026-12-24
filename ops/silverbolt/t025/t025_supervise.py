#!/usr/bin/env python3
# T025 (silverbolt, LOCAL): 1) puts /learned_gap_scorer_shadow + /learned_gap_scorer_path on every new rosmaster
# (initial launch and benchmark relaunch) within ~0.2 s of it coming up, before move_base_flex loads DynamicGap;
# 2) runs `rosrun dynamic_gap il_score_labels __ns:=/rto` while /benchmark_resume is true, restarts it if it dies;
# 3) move_base_flex watchdog (jazz T040): a "move_base_flex ... process has died" line in the launch log after
#    benchmark_resume -> writes MBF_DIED and stops the run.
import sys, time, os, subprocess, xmlrpc.client, datetime
R, LOG, MODEL = sys.argv[1], sys.argv[2], sys.argv[3]
M = "http://127.0.0.1:11311"
out = open(R + "/logs/supervise.log", "a", buffering=1)
def log(*a): out.write(datetime.datetime.now().strftime("%H:%M:%S.%f")[:-3] + " " + " ".join(map(str, a)) + "\n")
def master():
    try: return xmlrpc.client.ServerProxy(M)
    except Exception: return None
def get(m, k):
    try:
        c, _, v = m.getParam("/t025_supervise", k); return v if c == 1 else None
    except Exception: return "DOWN"
labels = None; nlabels = 0; resume_seen = False; log_off = 0; mbf_seen = False; last_launch = time.time()
log("start", R, LOG, MODEL)
while True:
    m = master(); sh = get(m, "/learned_gap_scorer_shadow")
    # start_trials.launch uploads learned_gap_scorer_path="" right after the master starts: keep re-asserting it
    if sh is None or (sh != "DOWN" and get(m, "/learned_gap_scorer_path") not in (MODEL, "DOWN")):
        try:
            m.setParam("/t025_supervise", "/learned_gap_scorer_shadow", True)
            m.setParam("/t025_supervise", "/learned_gap_scorer_path", MODEL)
            log("set shadow params on new master")
        except Exception as e: log("set failed", e)
    res = get(m, "/benchmark_resume")
    if res is True and not resume_seen:
        resume_seen = True; log_off = os.path.getsize(LOG) if os.path.exists(LOG) else 0; log("benchmark_resume true, log offset", log_off)
    if res is True and (labels is None or labels.poll() is not None):
        if labels is not None: log("il_score_labels exited rc", labels.returncode, "-> restart")
        nlabels += 1
        labels = subprocess.Popen(["bash", "-c", "source /root/.bashrc_il; exec rosrun dynamic_gap il_score_labels __ns:=/rto"],
                                  stdout=open(R + "/logs/il_score_labels.log", "a"), stderr=subprocess.STDOUT)
        log("started il_score_labels #%d pid %d" % (nlabels, labels.pid))
    if resume_seen and os.path.exists(LOG):
        with open(LOG, errors="replace") as f:
            f.seek(log_off); txt = f.read(); log_off = f.tell()
        for line in txt.splitlines():
            if "move_base_flex" in line and "has died" in line:
                log("WATCHDOG:", line.strip())
                if not os.path.exists(R + "/video/video_done"):
                    open(R + "/MBF_DIED", "a").write(line + "\n")
                    subprocess.call(["pkill", "-INT", "-f", "benchmark_resume:=true"]); time.sleep(3)
                    subprocess.call(["pkill", "-f", "roslaunch"]); log("run stopped by watchdog")
    if subprocess.call(["pgrep", "-f", "bin/[r]oslaunch"], stdout=subprocess.DEVNULL) == 0: last_launch = time.time()
    if (resume_seen and time.time() - last_launch > 60) or os.path.exists(R + "/video/video_done"):
        log("launch gone / video_done -> exit"); break
    time.sleep(0.2)
if labels is not None and labels.poll() is None: labels.terminate()
