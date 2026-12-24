# T031 (silverbolt): copy of T029 plot_heatmaps_t029.py; changes: short LABELs, third pair sun_ff03 vs nodyn, footer in two rows
# (marker legend + mean time above the run legend), annotation boxes measured and moved inside the right panel, overlap self-check.
# T029 (silverbolt): copy of jazz T039b plot_heatmaps.py; changes: LABEL nodyn, PAIRS, nodyn added to the summary run lists (lines with "silverbolt_ff0_nodyn").
# T039b (jazz): "Do the paths differ? A vs B" figures for the Ewan-replication runs.
# Per environment (v2..v11) and comparison: (1) all robot paths over pedestrian-occupancy heatmap, with contacts,
# start/goal, walls; (2) robot occupancy B - A (diverging) over faint ped occupancy, with annotations.
# Also summary.csv (per run x environment). matplotlib Agg only.
# usage: python3 plot_heatmaps.py <tracks.pkl from extract_tracks.py> <episodes.csv> <contacts.csv> <out_dir>
import sys, os, csv, math, pickle
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, ListedColormap
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.lines import Line2D
from scipy.ndimage import gaussian_filter, maximum_filter

pkl, epf, ctf, outd = sys.argv[1:5]
os.makedirs(outd, exist_ok=True)
D = pickle.load(open(pkl, "rb")); TR, MAPS = D["episodes"], D["maps"]
EP = list(csv.DictReader(open(epf))); CT = list(csv.DictReader(open(ctf)))
DT, CELL, SIGMA = 0.1, 0.1, 0.4
BOX_R, BOX_N, CROWD_R, CROWD_N, OPEN_DEG, MIN_EV, MERGE = 1.5, 3, 3.0, 8, 180.0, 1.0, 1.0
STAGES = ["v%d" % i for i in range(2, 12)]
LABEL = {"jazz_ff0": "jazz, ff 0", "sun_ff0": "sunstreaker, ff 0", "sun_ff03": "sunstreaker, ff 0.3"}
LABEL["silverbolt_ff0_nodyn"] = "no-dyn global planner"   # T031
LABEL["jazz_ff0"] = "jazz"; LABEL["sun_ff0"] = "sunstreaker"   # T031
COL_A, COL_B = "#257de0", "#f47230"   # validated categorical slots 1/2
PAIRS = [("jazz_ff0", "silverbolt_ff0_nodyn"), ("sun_ff0", "silverbolt_ff0_nodyn"), ("sun_ff03", "silverbolt_ff0_nodyn")]   # T029, T031
GREY, TXT2 = "#666666", "#666666"

def surrounded(rel, n_min):
    """>= n_min peds in rel (k x 2, already within radius) and widest angular opening between them < OPEN_DEG."""
    if len(rel) < n_min: return False
    a = np.sort(np.arctan2(rel[:, 1], rel[:, 0]))
    gaps = np.diff(np.concatenate([a, a[:1] + 2 * np.pi]))
    return np.degrees(gaps.max()) < OPEN_DEG

def events(flags):
    """boolean 10 Hz series -> list of (i0, i1) events: gaps < MERGE s merged, events >= MIN_EV s kept."""
    ev = []; i = 0; n = len(flags)
    while i < n:
        if flags[i]:
            j = i
            while j + 1 < n and flags[j + 1]: j += 1
            if ev and (i - ev[-1][1] - 1) * DT < MERGE: ev[-1] = (ev[-1][0], j)
            else: ev.append((i, j))
            i = j + 1
        else: i += 1
    return [(a, b) for a, b in ev if (b - a + 1) * DT >= MIN_EV]

def episode_metrics(tr):
    R, P = tr["robot"], tr["peds"]
    rel = P - R[:, None, :]; d = np.hypot(rel[..., 0], rel[..., 1])
    box = np.zeros(len(R), bool); crowd = np.zeros(len(R), bool)
    for i in range(len(R)):
        di = d[i]; ok = np.isfinite(di)
        box[i] = surrounded(rel[i][ok & (di <= BOX_R)], BOX_N)
        crowd[i] = surrounded(rel[i][ok & (di <= CROWD_R)], CROWD_N)
    be, ce = events(box), events(crowd)
    return dict(box_ev=be, crowd_ev=ce, crowd_s=sum((b - a + 1) * DT for a, b in ce), box_flags=box, crowd_flags=crowd)

# ---- per-episode metrics + summary.csv
MET = {k: episode_metrics(v) for k, v in TR.items()}
def eps(run, stage): return sorted(k for k in TR if k[0] == run and k[1] == stage)
def ep_rows(run, stage): return [e for e in EP if e["run"] == run and e["stage"] == stage]
def contacts(run, stage): return [c for c in CT if c["run"] == run and c["stage"] == stage]

def cond_stats(run, stage):
    ks = eps(run, stage); er = ep_rows(run, stage); cs = contacts(run, stage)
    be = sum(len(MET[k]["box_ev"]) for k in ks); bk = sum(1 for k in ks if MET[k]["box_ev"])
    ce = sum(len(MET[k]["crowd_ev"]) for k in ks); ck = sum(1 for k in ks if MET[k]["crowd_ev"])
    g = [float(e["duration_s"]) for e in er if e["result"] == "GOAL"]
    return dict(run=run, stage=stage, episodes=len(ks), goals=len(g), contacts=len(cs),
                contact_episodes=len(set(c["episode"] for c in cs)), boxed_in_events=be, boxed_in_episodes=bk,
                crowd_events=ce, crowd_episodes=ck,
                in_crowd_s_per_episode=round(sum(MET[k]["crowd_s"] for k in ks) / max(len(ks), 1), 2),
                mean_time_to_goal_s=round(float(np.mean(g)), 1) if g else "")

rows = [cond_stats(r, s) for r in ("jazz_ff0", "sun_ff03", "sun_ff0", "silverbolt_ff0_nodyn") for s in STAGES]
for r in ("jazz_ff0", "sun_ff03", "sun_ff0", "silverbolt_ff0_nodyn"):
    sub = [x for x in rows if x["run"] == r]; n = sum(x["episodes"] for x in sub)
    tot = dict(run=r, stage="all", episodes=n, goals=sum(x["goals"] for x in sub))
    for f in ("contacts", "contact_episodes", "boxed_in_events", "boxed_in_episodes", "crowd_events", "crowd_episodes"):
        tot[f] = sum(x[f] for x in sub)
    tot["in_crowd_s_per_episode"] = round(sum(x["in_crowd_s_per_episode"] * x["episodes"] for x in sub) / n, 2)
    g = [float(e["duration_s"]) for e in EP if e["run"] == r and e["result"] == "GOAL"]
    tot["mean_time_to_goal_s"] = round(float(np.mean(g)), 1)
    rows.append(tot)
with open(os.path.join(outd, "summary.csv"), "w") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
STAT = {(x["run"], x["stage"]): x for x in rows}

# ---- grids
def map_for(stage, runs):
    return MAPS[TR[eps(runs[0], stage)[0]]["session"]]

def grid_frame(mp, keys):
    """plot window: the whole map (gru_learn is an open room; its only walls are the border)."""
    g = mp["grid"]; r = mp["res"]
    return (mp["ox"], mp["ox"] + round(g.shape[1] * r, 2), mp["oy"], mp["oy"] + round(g.shape[0] * r, 2))

def hist(pts, fr):
    x0, x1, y0, y1 = fr
    pts = pts[np.isfinite(pts).all(1)]
    H, _, _ = np.histogram2d(pts[:, 1], pts[:, 0], bins=[int(round((y1 - y0) / CELL)), int(round((x1 - x0) / CELL))],
                             range=[[y0, y1], [x0, x1]])
    return H

def smooth(H): return gaussian_filter(H, SIGMA / CELL, mode="constant")

def ped_occ(keys, fr):
    frames = sum(len(TR[k]["t"]) for k in keys)
    H = sum(hist(TR[k]["peds"].reshape(-1, 2), fr) for k in keys)
    return smooth(H / frames / CELL ** 2)            # time-averaged peds per m^2

def robot_occ(keys, fr):
    H = sum(hist(TR[k]["robot"], fr) for k in keys) * DT / len(keys)
    return smooth(H / CELL ** 2)                       # seconds per m^2 per episode

def draw_walls(ax, mp, fr):
    g = mp["grid"]; r = mp["res"]
    ext = (mp["ox"], mp["ox"] + g.shape[1] * r, mp["oy"], mp["oy"] + g.shape[0] * r)
    occ = np.ma.masked_where(g < 50, np.ones_like(g, dtype=float))
    ax.imshow(occ, origin="lower", extent=ext, cmap=ListedColormap(["#3a3a3a"]), vmin=0, vmax=1, interpolation="nearest", zorder=3)
    ax.set_xlim(fr[0], fr[1]); ax.set_ylim(fr[2], fr[3]); ax.set_aspect("equal")
    ax.tick_params(labelsize=6, colors=TXT2, length=2)
    for s in ax.spines.values(): s.set_color("#bbbbbb"); s.set_linewidth(0.6)

def robot_at(key, t):
    tr = TR[key]; return np.interp(t, tr["t"], tr["robot"][:, 0]), np.interp(t, tr["t"], tr["robot"][:, 1])

PED_CMAP = LinearSegmentedColormap.from_list("peds", ["#ffffff", "#d9d9d9", "#9a9a9a", "#4d4d4d"])
DIV_CMAP = LinearSegmentedColormap.from_list("div", [COL_A, "#9dc8f7", "#efefef", "#f9b896", COL_B])

def legend_text(run, stage):
    s = STAT[(run, stage)]
    return "%s: %d contacts · boxed in %d events (%d episodes) · in a crowd %.1f s per episode" % (
        LABEL[run], s["contacts"], s["boxed_in_events"], s["boxed_in_episodes"], s["in_crowd_s_per_episode"])

def annotate_diff(ax, diff, fr, A, B):
    """2-3 largest |B-A| blobs; integrate the difference over a 1.5 m disk -> seconds per episode."""
    x0, x1, y0, y1 = fr
    ny, nx = diff.shape; yy, xx = np.mgrid[0:ny, 0:nx]
    peaks = (np.abs(diff) == maximum_filter(np.abs(diff), size=int(3.0 / CELL))) & (np.abs(diff) > 0)
    cand = sorted(zip(*np.nonzero(peaks)), key=lambda p: -abs(diff[p]))
    out = []
    for (iy, ix) in cand:
        if any(math.hypot(ix - a, iy - b) * CELL < 3.0 for a, b, _ in out): continue  # distinct places only
        disk = (xx - ix) ** 2 + (yy - iy) ** 2 <= (1.5 / CELL) ** 2
        sec = diff[disk].sum() * CELL ** 2
        if abs(sec) < 0.3: continue
        out.append((ix, iy, sec))
        if len(out) == 3: break
    if not out: return out, []
    # labels pushed radially away from the centroid of the marked spots, then kept >= 1.6 m apart vertically
    cx = np.mean([x0 + (a + 0.5) * CELL for a, _, _ in out]); cy = np.mean([y0 + (b + 0.5) * CELL for _, b, _ in out])
    placed = []; arts = []
    for ix, iy, sec in out:
        x = x0 + (ix + 0.5) * CELL; y = y0 + (iy + 0.5) * CELL
        vx, vy = x - cx, y - cy; n = math.hypot(vx, vy)
        if n < 0.5: vx, vy, n = 0.0, -1.0, 1.0
        tx = min(max(x + 5.0 * vx / n, x0 + 5.5), x1 - 5.5); ty = min(max(y + 4.0 * vy / n, y0 + 1.5), y1 - 1.5)
        for _ in range(12):
            if all(abs(ty - py) >= 1.6 or abs(tx - px) >= 11 for px, py in placed): break
            ty = ty - 1.7 if ty - 1.7 > y0 + 1 else ty + 3.4
        placed.append((tx, ty))
        who = B if sec > 0 else A
        arts.append(ax.annotate("%s: ~%.1f s longer here" % (LABEL[who], abs(sec)), (x, y), (tx, ty),
                    fontsize=6, color="#191919", ha="center", va="center", zorder=8,
                    bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#bbbbbb", lw=0.5, alpha=1.0)))   # T031: leader added after fit_inside
    return out, arts

WALL_PAD = 0.9   # m: keep annotation boxes off the map-border wall drawn inside the axes

def fit_inside(fig, ax, arts, markers, margin=3, mk_r=9, tg_r=4):
    """T031: place each annotation box (its text position, data coords) inside ax, off the border wall, and clear of the
    start/goal markers, every target spot and the boxes placed before it. Candidates are the planned position shifted
    on a 4 px grid, tried nearest first; the first free one is taken (the planned position if it is already free)."""
    if not arts: return
    from matplotlib.transforms import Bbox
    fig.canvas.draw(); r = fig.canvas.get_renderer(); inv = ax.transData.inverted()
    x0, x1 = ax.get_xlim(); y0, y1 = ax.get_ylim()
    (ix0, iy0), (ix1, iy1) = ax.transData.transform((x0 + WALL_PAD, y0 + WALL_PAD)), ax.transData.transform((x1 - WALL_PAD, y1 - WALL_PAD))
    obst = [Bbox.from_extents(px - mk_r, py - mk_r, px + mk_r, py + mk_r) for px, py in (ax.transData.transform(m) for m in markers)]
    obst += [Bbox.from_extents(px - tg_r, py - tg_r, px + tg_r, py + tg_r) for px, py in (ax.transData.transform(a.xy) for a in arts)]
    steps = sorted(((dx, dy) for dx in range(-400, 401, 4) for dy in range(-300, 301, 4)), key=lambda d: (d[0] ** 2 + (1.5 * d[1]) ** 2))
    for a in arts:
        b = a.get_bbox_patch().get_window_extent(r)
        for dx, dy in steps:
            c = b.translated(dx, dy)
            if c.x0 < ix0 + margin or c.x1 > ix1 - margin or c.y0 < iy0 + margin or c.y1 > iy1 - margin: continue
            if any(c.overlaps(o) for o in obst): continue
            break
        else:
            dx = dy = 0   # no free spot found: leave it, layout_problems will report it
        if dx or dy:
            px, py = ax.transData.transform(a.xyann); a.xyann = tuple(inv.transform((px + dx, py + dy)))
        obst.append(b.translated(dx, dy).padded(margin / 2))

def layout_problems(fig, ax2, arts, texts, markers, mk_r=7, tg_r=3):
    """T031: list of overlaps / out-of-bounds among the text artists we place (checked after drawing)."""
    fig.canvas.draw(); r = fig.canvas.get_renderer(); probs = []; F = fig.bbox; axb = ax2.get_window_extent(r)
    boxes = [(n, t.get_tightbbox(r)) for n, t in texts] + [("ann%d" % i, a.get_bbox_patch().get_window_extent(r)) for i, a in enumerate(arts)]
    for n, b in boxes:
        if b.x0 < F.x0 or b.x1 > F.x1 or b.y0 < F.y0 or b.y1 > F.y1: probs.append("%s outside figure" % n)
    for what, rad, pts in (("start/goal", mk_r, markers), ("a target spot", tg_r, [a.xy for a in arts])):
        for (mx, my) in pts:
            px, py = ax2.transData.transform((mx, my))
            for i, a in enumerate(arts):
                b = a.get_bbox_patch().get_window_extent(r)
                if b.x0 < px + rad and b.x1 > px - rad and b.y0 < py + rad and b.y1 > py - rad: probs.append("ann%d covers %s" % (i, what))
    x0, x1 = ax2.get_xlim(); y0, y1 = ax2.get_ylim()
    (wx0, wy0), (wx1, wy1) = ax2.transData.transform((x0 + WALL_PAD, y0 + WALL_PAD)), ax2.transData.transform((x1 - WALL_PAD, y1 - WALL_PAD))
    for i, a in enumerate(arts):
        b = a.get_bbox_patch().get_window_extent(r)
        if b.x0 < wx0 or b.x1 > wx1 or b.y0 < wy0 or b.y1 > wy1: probs.append("ann%d on border wall" % i)
        if b.x0 < axb.x0 or b.x1 > axb.x1 or b.y0 < axb.y0 or b.y1 > axb.y1: probs.append("ann%d outside right panel" % i)
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            if boxes[i][1].overlaps(boxes[j][1]): probs.append("%s overlaps %s" % (boxes[i][0], boxes[j][0]))
    return probs

def figure(A, B, stage):
    kA, kB = eps(A, stage), eps(B, stage); keys = kA + kB
    mp = map_for(stage, [A, B]); fr = grid_frame(mp, keys); ext = fr
    po = ped_occ(keys, fr)
    tr0 = TR[keys[0]]
    W = 1160 / 150; aspect = (fr[3] - fr[2]) / (fr[1] - fr[0])
    HEAD, FOOT = 0.95, 1.0; ph = W * 0.385 * aspect; H = ph + HEAD + FOOT
    fig = plt.figure(figsize=(W, H), dpi=150)
    top = 1 - HEAD / H; bot = FOOT / H
    fig.text(0.02, 1 - 0.12 / H, "Do the paths differ? %s vs %s" % (LABEL[A], LABEL[B]),
             fontsize=11, weight="bold", color="#191919", va="top")
    fig.text(0.02, 1 - 0.40 / H,
             "Environment: map gru_learn · %s · %d peds  |  ped speed vmax 0.25 m/s  |  planner DynamicGap  |  %d episodes per condition"
             % (tr0["scenario"], tr0["peds"].shape[1], len(kA)), fontsize=6.5, color="#191919", va="top")
    fig.text(0.02, 1 - 0.58 / H,
             "contact = ped centre ≤ 0.55 m from robot centre · boxed in = 3+ peds within 1.5 m and widest angular opening between them < 180° · "
             "in a crowd = 8+ peds within 3 m, same surround rule\nevents last ≥ 1 s, gaps < 1 s merged · occupancy maps Gaussian-smoothed σ = 0.4 m · "
             "A = %s, B = %s · walls = map border (open room)" % (LABEL[A], LABEL[B]), fontsize=5.5, color=TXT2, va="top", linespacing=1.4)
    ax1 = fig.add_axes([0.04, bot, 0.385, top - bot]); ax2 = fig.add_axes([0.535, bot, 0.385, top - bot])
    # (1) all paths
    im = ax1.imshow(po, origin="lower", extent=ext, cmap=PED_CMAP, vmin=0, interpolation="bilinear", zorder=1)
    for run, ks, col in ((A, kA, COL_A), (B, kB, COL_B)):
        for k in ks: ax1.plot(*TR[k]["robot"].T, color=col, lw=0.9, alpha=0.25, zorder=4, solid_capstyle="round")
        for c in contacts(run, stage):
            x, y = robot_at((run, stage, int(c["episode"])), float(c["t"]))
            ax1.plot(x, y, marker="x", ms=4, mew=1.1, color="#c00000", zorder=7)
    st, gl = tr0["start"], tr0["goal"]
    ax1.plot(*st, "o", ms=7, mfc="white", mec="#191919", mew=0.8, zorder=6)
    ax1.plot(*gl, "*", ms=11, mfc="white", mec="#191919", mew=0.8, zorder=6)
    draw_walls(ax1, mp, fr); ax1.set_title("All paths overlaid", fontsize=8, loc="left", color="#191919")
    cb = fig.colorbar(im, ax=ax1, fraction=0.045, pad=0.015); cb.ax.tick_params(labelsize=5.5, colors=TXT2)
    cb.set_label("Pedestrian occupancy (time-averaged pedestrians per m$^2$)", fontsize=5.5, color=TXT2)
    # (2) difference
    diff = robot_occ(kB, fr) - robot_occ(kA, fr); lim = max(np.abs(diff).max(), 1e-6)
    ax2.imshow(po, origin="lower", extent=ext, cmap=PED_CMAP, vmin=0, vmax=po.max() * 2.5, interpolation="bilinear", zorder=1)
    dm = np.ma.masked_where(np.abs(diff) < lim * 0.03, diff)
    im2 = ax2.imshow(dm, origin="lower", extent=ext, cmap=DIV_CMAP, vmin=-lim, vmax=lim, interpolation="bilinear", alpha=0.9, zorder=2)
    ax2.plot(*st, "o", ms=7, mfc="white", mec="#191919", mew=0.8, zorder=6)
    ax2.plot(*gl, "*", ms=11, mfc="white", mec="#191919", mew=0.8, zorder=6)
    draw_walls(ax2, mp, fr); ax2.set_title("Where each planner spends more time (B − A)", fontsize=8, loc="left", color="#191919")
    cb2 = fig.colorbar(im2, ax=ax2, fraction=0.045, pad=0.015); cb2.ax.tick_params(labelsize=5.5, colors=TXT2)
    cb2.set_label("robot time per episode, B − A (s per m$^2$)\n← more A  ·  more B →", fontsize=5.5, color=TXT2)
    ann, arts = annotate_diff(ax2, diff, fr, A, B)
    # legend under panels
    h = [Line2D([], [], color=COL_A, lw=1.5), Line2D([], [], color=COL_B, lw=1.5),
         Line2D([], [], ls="", marker="x", color="#c00000", mew=1.1, ms=4),
         Line2D([], [], ls="", marker="o", mfc="white", mec="#191919", ms=5),
         Line2D([], [], ls="", marker="*", mfc="white", mec="#191919", ms=7)]
    # T031: two footer rows. Upper row (below the tick labels): marker legend under the left panel, mean time under the right.
    # Lower row: the two run lines across the full width, so a long run label can't run into anything.
    lg1 = fig.legend(h[:2], [legend_text(A, stage), legend_text(B, stage)], loc="lower left", bbox_to_anchor=(0.02, 0.06 / H),
               fontsize=6.5, frameon=False, handlelength=1.6, labelcolor="#191919")
    lg2 = fig.legend(h[2:], ["contact (robot position)", "start", "goal"], loc="lower left", bbox_to_anchor=(0.02, 0.44 / H),
               ncol=3, fontsize=6, frameon=False, handlelength=1.2, labelcolor="#191919", columnspacing=1.0)
    tA, tB = STAT[(A, stage)]["mean_time_to_goal_s"], STAT[(B, stage)]["mean_time_to_goal_s"]
    tx = fig.text(0.535, 0.50 / H, "mean time to goal: A %s s · B %s s" % (tA, tB), fontsize=6, color=TXT2)
    fit_inside(fig, ax2, arts, [st, gl])
    for a in arts:   # T031: leaders drawn under every box, so a line never crosses another box's text
        ax2.annotate("", a.xy, a.xyann, zorder=7.5, annotation_clip=False,
                     arrowprops=dict(arrowstyle="-", color="#191919", lw=0.6, shrinkA=0, shrinkB=2))
    probs = layout_problems(fig, ax2, arts, [("run legend", lg1), ("marker legend", lg2), ("mean time", tx),
                                             ("ax1 xticks", ax1.xaxis), ("ax2 xticks", ax2.xaxis)], [st, gl])
    return fig, ann, probs

pdf = PdfPages(os.path.join(outd, "heatmaps.pdf"))
log = []
for A, B in PAIRS:
    for s in STAGES:
        fig, ann, probs = figure(A, B, s)
        name = "%s_vs_%s_%s.png" % (A, B, s)
        fig.savefig(os.path.join(outd, name), dpi=150); pdf.savefig(fig); plt.close(fig)
        log.append("%s annotations: %s  layout: %s" % (name, ["%+.1f s" % a[2] for a in ann], probs or "ok")); print(log[-1], flush=True)
pdf.close()
