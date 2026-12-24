# T033 (silverbolt): export compact path data for a heatmap figure from T029's tracks_all.pkl.
# usage (in il_aditya): python3 export_paths_t033.py <tracks_all.pkl> <contacts_all.csv> <out.npz>
# Pedestrian occupancy = T039b plot_heatmaps.py ped_occ() (0.1 m bins over the map extent, peds per m^2,
# Gaussian sigma 0.4 m), pooled over all 4 runs' episodes of a stage. Samples 0-3 of every track are dropped
# everywhere (T029 pre-reset artifact).
import sys, csv, pickle
import numpy as np
from scipy.ndimage import gaussian_filter

pkl, ctf, out = sys.argv[1:4]
D = pickle.load(open(pkl, "rb")); TR, MAPS = D["episodes"], D["maps"]
CT = list(csv.DictReader(open(ctf)))
RUNS = ["jazz_ff0", "sun_ff0", "sun_ff03", "silverbolt_ff0_nodyn"]
STAGES = ["v%d" % i for i in range(2, 12)]
DROP, CELL, SIGMA, NEAR = 4, 0.1, 0.4, 1.5
O = {}

def eps(run, stage): return sorted(k for k in TR if k[0] == run and k[1] == stage)
def trimmed(k):
    tr = TR[k]; return tr["t"][DROP:], tr["robot"][DROP:], tr["peds"][DROP:]

# map (all 6 session maps are the same gru_learn grid; checked in T029 and again here)
m0 = MAPS[sorted(MAPS)[0]]
assert all(np.array_equal(MAPS[m]["grid"], m0["grid"]) for m in MAPS)
g = m0["grid"]
O["map_grid"] = np.where(g < 0, 255, g).astype(np.uint8)          # 0 free, 100 occupied, 255 unknown
O["map_meta"] = np.array([m0["res"], m0["ox"], m0["oy"]], np.float32)
fr = (m0["ox"], m0["ox"] + round(g.shape[1] * m0["res"], 2), m0["oy"], m0["oy"] + round(g.shape[0] * m0["res"], 2))
O["pedocc_extent"] = np.array(fr, np.float32)
NB = [int(round((fr[3] - fr[2]) / CELL)), int(round((fr[1] - fr[0]) / CELL))]

def hist(pts):
    pts = pts[np.isfinite(pts).all(1)]
    H, _, _ = np.histogram2d(pts[:, 1], pts[:, 0], bins=NB, range=[[fr[2], fr[3]], [fr[0], fr[1]]])
    return H

info = []
for s in STAGES:
    keys = [k for r in RUNS for k in eps(r, s)]
    assert len(keys) == 20, (s, len(keys))
    st = {tuple(TR[k]["start"]) for k in keys}; gl = {tuple(TR[k]["goal"]) for k in keys}
    assert len(st) == 1 and len(gl) == 1, (s, st, gl)
    O["start__" + s] = np.array(st.pop(), np.float32); O["goal__" + s] = np.array(gl.pop(), np.float32)
    # paths + contacts
    for k in keys:
        run, _, n = k
        t, R, P = trimmed(k)
        O["path__%s__%s__ep%d" % (run, s, n)] = R.astype(np.float32)
        tf, Rf = TR[k]["t"], TR[k]["robot"]
        cts = [float(c["t"]) for c in CT if c["run"] == run and c["stage"] == s and int(c["episode"]) == n]
        O["contact__%s__%s__ep%d" % (run, s, n)] = np.array(
            [[np.interp(tc, tf, Rf[:, 0]), np.interp(tc, tf, Rf[:, 1])] for tc in cts], np.float32).reshape(-1, 2)
    # pedestrian occupancy, pooled over all runs
    frames = sum(len(trimmed(k)[0]) for k in keys)
    H = sum(hist(trimmed(k)[2].reshape(-1, 2)) for k in keys)
    O["pedocc__" + s] = gaussian_filter(H / frames / CELL ** 2, SIGMA / CELL, mode="constant").astype(np.float32)
    # first time the robot is within NEAR m of any ped (jazz_ff0 + nodyn episodes)
    first = {}
    for k in eps("jazz_ff0", s) + eps("silverbolt_ff0_nodyn", s):
        t, R, P = trimmed(k)
        d = np.nanmin(np.hypot(P[..., 0] - R[:, None, 0], P[..., 1] - R[:, None, 1]), axis=1)
        idx = np.nonzero(d <= NEAR)[0]
        if len(idx): first[k] = float(t[idx[0]])
    tmed = float(np.median(list(first.values())))
    # representative nodyn episode: the one whose own first-approach time is closest to the median
    cand = [k for k in eps("silverbolt_ff0_nodyn", s) if k in first]
    kr = min(cand, key=lambda k: (abs(first[k] - tmed), k[2]))
    t, R, P = trimmed(kr)
    i = int(np.argmin(np.abs(t - tmed)))
    p = P[i]; p = p[np.isfinite(p).all(1)]
    O["peds_snap__" + s] = p.astype(np.float32)
    O["peds_snap_meta__" + s] = np.array([kr[2], tmed, t[i], R[i, 0], R[i, 1], len(first)], np.float32)
    info.append("%s: median first-within-%.1fm t=%.2f s over %d/10 eps (jazz_ff0+nodyn); snapshot nodyn ep%d "
                "(its own first approach %.2f s), sample t=%.2f, %d peds; pedocc max %.3f, frames %d"
                % (s, NEAR, tmed, len(first), kr[2], first[kr], t[i], len(p), O["pedocc__" + s].max(), frames))
    print(info[-1], flush=True)

np.savez_compressed(out, **O)
print("keys", len(O), "paths", sum(k.startswith("path__") for k in O),
      "contacts", sum(len(O[k]) for k in O if k.startswith("contact__")))
