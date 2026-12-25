#!/usr/bin/env python3
"""T039: merge, summarise and plot. Runs in il_aditya (matplotlib 3.7).
  python3 t039_plot.py <ped_speed_vs_rtf_bags.csv> <jazz_vmax0.5_rtf.csv> <outdir>
Writes <outdir>/ped_speed_vs_rtf.csv (bag rows + jazz RTF-only rows), summary_by_source.csv, ped_speed_vs_rtf.png.
"""
import csv
import os
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

bag_csv, jazz_csv, outdir = sys.argv[1:4]
rows = list(csv.DictReader(open(bag_csv)))
keys = list(rows[0].keys())
jazz = list(csv.DictReader(open(jazz_csv)))
for j in jazz:
    r = {k: j.get(k, "") for k in keys}
    r["note"] = "RTF only: OneDrive has no bag for jazz's 0.5 evals"
    rows.append(r)
with open(os.path.join(outdir, "ped_speed_vs_rtf.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, keys)
    w.writeheader()
    w.writerows(rows)


def num(r, k):
    try:
        return float(r[k])
    except (ValueError, KeyError):
        return float("nan")


def vkey(r):
    return "" if r["vmax_setting"] in ("", None) else ("%g" % float(r["vmax_setting"]))


# ---- summary per source
summ = []
for src in dict.fromkeys(r["source"] for r in rows):
    rs = [r for r in rows if r["source"] == src]
    def med(k):
        v = np.array([num(r, k) for r in rs])
        v = v[~np.isnan(v)]
        return round(float(np.median(v)), 3) if len(v) else ""
    def rng(k):
        v = np.array([num(r, k) for r in rs])
        v = v[~np.isnan(v)]
        return "%.3f-%.3f" % (v.min(), v.max()) if len(v) else ""
    vs = rs[0]["vmax_setting"]
    wall = med("ped_speed_wall_median")
    summ.append(dict(source=src, pc=rs[0]["pc"], vmax=vs, n_episodes=len(rs),
                     rtf_median=med("rtf"), rtf_range=rng("rtf"),
                     sim_speed_median=med("ped_speed_sim_median"), sim_speed_range=rng("ped_speed_sim_median"),
                     wall_speed_median=wall,
                     wall_over_vmax=round(wall / float(vs), 3) if wall != "" and vs not in ("", None) else "",
                     twist_median=med("twist_speed_median"), vmax_agent=med("vmax_agent_median")))
with open(os.path.join(outdir, "summary_by_source.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, list(summ[0].keys()))
    w.writeheader()
    w.writerows(summ)
for s in summ:
    print(s)

# ---- plot: two panels, shared x (RTF); colour = VMAX, marker = PC
COL = {"0.5": "#257de0", "0.25": "#f47230", "": "#6b6b6b"}
LAB = {"0.5": "VMAX 0.5", "0.25": "VMAX 0.25", "": "VMAX not recorded (summer 2026-06)"}
MRK = {"silverbolt": "o", "sunstreaker": "s", "jazz": "^"}
INK, INK2, GRID = "#1f1f1f", "#6b6b6b", "#e4e4e4"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False})
fig, axs = plt.subplots(1, 2, figsize=(12, 5.2), sharex=True)
x_line = np.linspace(0.3, 1.0, 100)
# wall-clock constant: per-sim speed = k * VMAX / RTF, with k = median(wall/VMAX) over all bag episodes
ks = [num(r, "ped_speed_wall_median") / float(r["vmax_setting"]) for r in rows
      if r["vmax_setting"] not in ("",) and not np.isnan(num(r, "ped_speed_wall_median"))]
k = float(np.median(ks))
for ax, col, ttl in ((axs[0], "ped_speed_sim_median", "Ped speed per SIM second"),
                     (axs[1], "ped_speed_wall_median", "Ped speed per WALL second")):
    ax.grid(True, color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    for v in ("0.5", "0.25"):
        y = k * float(v) / x_line if col.endswith("sim_median") else np.full_like(x_line, k * float(v))
        ax.plot(x_line, y, color=COL[v], lw=1.5, ls="--", alpha=0.8)
    for pc in MRK:
        for v in COL:
            pts = [(num(r, "rtf"), num(r, col)) for r in rows
                   if r["pc"] == pc and vkey(r) == v and not np.isnan(num(r, "rtf")) and not np.isnan(num(r, col))]
            if pts:
                a = np.array(pts)
                ax.scatter(a[:, 0], a[:, 1], s=42, marker=MRK[pc], color=COL[v], edgecolor="white", lw=1.0,
                           alpha=0.9, zorder=3)
    ax.set_xlabel("RTF (sim s / wall s, per episode)")
    ax.set_ylabel("median moving-ped speed (m/s)")
    ax.set_title(ttl, color=INK, loc="left", fontsize=11)
    ax.set_xlim(0.3, 1.0)
    ax.set_ylim(0, None)
# jazz 0.5 evals: RTF known, ped speed not recorded -> mark their RTF range (5-95 %) on the sim panel, at k*0.5/RTF
for src, lab, off in (("jazz_0.5_v3_eval", None, None), ("jazz_0.5_v10_eval", "jazz v3 + v10, 0.5\n(RTF only, predicted)", (8, 12)),
                      ("jazz_0.5_sg7_eval", "jazz sg7, 0.5\n(RTF only, predicted)", (-10, 14))):
    r = np.array([num(j, "rtf") for j in jazz if j["source"] == src])
    if len(r):
        lo, hi = np.percentile(r, 5), np.percentile(r, 95)
        axs[0].plot([lo, hi], [k * 0.5 / np.median(r)] * 2, color=COL["0.5"], lw=5, alpha=0.35, solid_capstyle="round")
        if lab:
            axs[0].annotate(lab, (np.median(r), k * 0.5 / np.median(r)), xytext=off, textcoords="offset points",
                            fontsize=8, color=INK2, ha="left" if off[0] > 0 else "center")
axs[0].annotate("dashed: k·VMAX/RTF, k=%.2f\n(wall-clock-constant model)" % k, (0.34, k * 0.5 / 0.34), xytext=(12, 0),
                textcoords="offset points", fontsize=8, color=INK2, va="center")
axs[1].annotate("dashed: k·VMAX, k=%.2f" % k, (0.75, k * 0.5), xytext=(0, 8), textcoords="offset points",
                fontsize=8, color=INK2)
from matplotlib.lines import Line2D
h = [Line2D([], [], ls="", marker="o", color=COL[v], ms=8, label=LAB[v]) for v in ("0.5", "0.25", "")]
h += [Line2D([], [], ls="", marker=MRK[p], color=INK2, mfc="none", ms=8, label=p) for p in MRK]
fig.legend(handles=h, loc="lower center", ncol=6, frameon=False, fontsize=9)
fig.suptitle("T039: pedsim ped speed vs real-time factor (one point per episode)", x=0.01, ha="left", color=INK)
fig.tight_layout(rect=(0, 0.07, 1, 0.97))
fig.savefig(os.path.join(outdir, "ped_speed_vs_rtf.png"), dpi=130)
print("k =", round(k, 3), "plot written")
