# T049 (jazz): per-episode RTF = (sim time / wall time) from each episode's reset to the next begin, in the recorder's episodes.csv.
# usage: python3 rtf_t049.py raw_episodes_events.csv scored_episodes.csv out.csv
import csv, sys
ev = list(csv.DictReader(open(sys.argv[1])))
resets = {int(e["episode"]): e for e in ev if e["event"] == "reset"}
begins = {int(e["episode"]): e for e in ev if e["event"] == "begin"}
sc = list(csv.DictReader(open(sys.argv[2])))
w = csv.writer(open(sys.argv[3], "w")); w.writerow(["stage", "episode", "session_episode", "sim_s", "wall_s", "rtf"])
for s in sc:
    i = int(s["session_episode"]); r, b = resets[i], begins.get(i + 1)
    if b is None: w.writerow([s["stage"], s["episode"], i, "", "", ""]); continue
    ds = float(b["sim_time"]) - float(r["sim_time"]); dw = float(b["wall_time"]) - float(r["wall_time"])
    w.writerow([s["stage"], s["episode"], i, round(ds, 2), round(dw, 2), round(ds / dw, 3)])
