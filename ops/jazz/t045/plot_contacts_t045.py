# T045 (jazz): one small panel per bag contact (the 3 s before contact start), to check the approach
# labels by eye. Robot = blue (track, disc r 0.225 m at contact start), contacting ped = orange,
# other peds within 4 m = grey (1 s tails), global plan 2 s before = aqua dashed. Window 5 x 5 m.
# usage (container): python3 plot_contacts_t045.py contacts_raw_t045.pkl features_t045.csv out_prefix
import sys, csv, math, pickle
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle

raw, feat, pre = sys.argv[1:4]
D = pickle.load(open(raw, "rb")); F = {r["cid"]: r for r in csv.DictReader(open(feat))}
BLUE, ORANGE, AQUA, GREY, INK, INK2 = "#257de0", "#f47230", "#00b894", "#9a9a9a", "#191919", "#666666"
cids = [c for c in F if c in D]
per = 20
for page in range(0, len(cids), per):
    sub = cids[page:page + per]
    fig, axs = plt.subplots(4, 5, figsize=(17, 14.5))
    for ax in axs.flat:
        ax.axis("off")
    for ax, c in zip(axs.flat, sub):
        d, f = D[c], F[c]; T0 = d["T0"]; pid = f["ped_id"]
        od = [o for o in d["odom"] if T0 - 3 <= o[0] <= T0 + 0.05]; o0 = od[-1]
        cx, cy = o0[1], o0[2]
        ax.axis("on"); ax.set_aspect("equal"); ax.set_xlim(cx - 2.5, cx + 2.5); ax.set_ylim(cy - 2.5, cy + 2.5)
        ax.tick_params(labelsize=6, colors=INK2)
        for s in ax.spines.values():
            s.set_color("#cccccc")
        pl = [p for p in d["plans"] if p[0] <= T0 - 2 and p[2]]
        if pl:
            xs, ys = zip(*pl[-1][2]); ax.plot(xs, ys, "--", color=AQUA, lw=1.5, zorder=1)
        fr = [p for p in d["peds"] if T0 - 3 <= p[0] <= T0 + 0.05]
        last = {a[0]: a for a in fr[-1][1]}
        for aid, a in last.items():
            if math.hypot(a[1] - cx, a[2] - cy) > 4:
                continue
            n = 10 if aid != pid else len(fr)
            tr = [next((b for b in p[1] if b[0] == aid), None) for p in fr[-n:]]
            tr = [b for b in tr if b]
            col = ORANGE if aid == pid else GREY
            ax.plot([b[1] for b in tr], [b[2] for b in tr], color=col, lw=2 if aid == pid else 1, zorder=2)
            ax.add_patch(Circle((a[1], a[2]), 0.225, color=col, zorder=3, ec="white", lw=1))
        ax.plot([o[1] for o in od], [o[2] for o in od], color=BLUE, lw=2, zorder=4)
        ax.add_patch(Circle((cx, cy), 0.225, color=BLUE, zorder=5, ec="white", lw=1))
        ax.add_patch(Circle((cx, cy), 0.55, fill=False, ls=":", color=INK2, lw=0.8, zorder=5))
        ax.set_title("%s\n%s | robot %s m/s, ped %s m/s\nn1.5=%s box=%s plan-ped %s m" % (
            c.replace("jazz_bestcase_nodyn_", "jbc_").replace("_035p", "")[:44], f["approach"], f["robot_speed"],
            f["ped_speed"], f["peds_1p5m"], f["boxed_in_3s"], f["plan_to_ped_m_2s"]), fontsize=7, color=INK)
    fig.suptitle("T045 contacts, 3 s before contact start: robot blue (start disc at contact, dotted 0.55 m), "
                 "contacting ped orange, other peds grey (1 s tails), global plan 2 s before aqua dashed",
                 fontsize=10, color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    out = "%s_%d.png" % (pre, page // per + 1); fig.savefig(out, dpi=80); print(out)
