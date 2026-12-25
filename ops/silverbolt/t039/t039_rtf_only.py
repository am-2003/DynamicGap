#!/usr/bin/env python3
"""T039: per-episode RTF for jazz's pedsim_vmax0.5 evals (v3, v10, sg7). OneDrive has only their episodes.csv
(no bags), so there is no ped speed for them; RTF uses the same window as t039_extract.py (reset_k -> begin_{k+1}).
  python3 t039_rtf_only.py <root of the downloaded repeat_* folders> <out.csv>
"""
import csv
import glob
import os
import sys

root, out = sys.argv[1], sys.argv[2]
rows = []
for f in sorted(glob.glob(os.path.join(root, "repeat_*", "chunk*", "*", "sessions", "il_gap_selection", "dgap_*",
                                       "episodes.csv"))):
    rel = os.path.relpath(f, root).split(os.sep)
    name = rel[0]
    if not any(k in name for k in ("_v3_", "_v10_", "_sg7_")):
        continue  # v7/sg5 on OneDrive are silverbolt's own sessions (same names as ~/il_share/evals), measured from bags
    ev = list(csv.DictReader(open(f)))
    resets = {int(r["episode"]): r for r in ev if r["event"] == "reset"}
    begins = {int(r["episode"]): r for r in ev if r["event"] == "begin"}
    for k in sorted(resets):
        r, n = resets[k], begins.get(k + 1)
        if n is None:
            continue
        ds, dw = float(n["sim_time"]) - float(r["sim_time"]), float(n["wall_time"]) - float(r["wall_time"])
        if ds < 5 or dw <= 0:
            continue
        rows.append(dict(source="jazz_0.5_" + name.split("_")[1] + "_eval", pc="jazz", vmax_setting=0.5,
                         session=rel[5], chunk=rel[1], episode=k, stage=r["stage"], sim_dur_s=round(ds, 2),
                         wall_dur_s=round(dw, 2), rtf=round(ds / dw, 4)))
with open(out, "w", newline="") as fh:
    w = csv.DictWriter(fh, list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)
print("wrote", out, len(rows))
