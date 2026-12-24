# T030 (silverbolt): how often did the shadow gap scorer agree with DynamicGap? no-dyn runs T025 (v7-v11) + T027 (v2-v6)
# Analysis only. Run in il_aditya (needs rosbag, numpy, scipy):
#   python3 agreement_t030.py OUT_DIR TRACKS_PKL EPISODES_CSV[,..] CONTACTS_CSV[,..] SESSION_ROOT [SESSION_ROOT ...]
# Source: /rto/manual_gap_sample in the session bags (shadow mode, f6c1553): DynamicGap drives, the model only scores.
#   candidates[i] is DynamicGap's gap trajectory i; dg_pick_idx = position of DynamicGap's pick (-1 if it did not
#   follow a gap trajectory); model_score finite only for feasible+shown candidates (the ones il_score_labels shows).
# A "decision" = one sample with dg_pick_idx >= 0, >= 1 finite model_score and the DG pick among the scored ones.
# p(DG pick) = softmax over the finite model_scores (exactly il_score_labels' percentage); agree = DG pick == argmax.
# Ped distance (centre to centre, map frame) from T029 tracks_nodyn.pkl (10 Hz); frames t < 0.7 s are dropped
# (T029: pre-reset ped positions in the first 4 frames).
import sys, os, csv, glob, math, pickle
import numpy as np
from scipy import stats
sys.path.insert(0, "/root/arena_ws/src/planners/dynamic_gap/il_tools")
import il_bags

out_dir, tracks_pkl, ep_csvs, ct_csvs, roots = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5:]
WIN, PED_NEAR, T_MIN_TRACK = 3.0, 1.5, 0.7
os.makedirs(out_dir, exist_ok=True)

def rows(paths):
    r = []
    for p in paths.split(","):
        r += list(csv.DictReader(open(p)))
    return r

EP, CT = rows(ep_csvs), rows(ct_csvs)
tracks = pickle.load(open(tracks_pkl, "rb"))["episodes"]
contacts = {}
for c in CT:
    contacts.setdefault((c["stage"], int(c["episode"])), []).append(c)

def find_session(name):
    for r in roots:
        g = glob.glob(os.path.join(r, "**", name), recursive=True)
        if g: return g[0]
    raise SystemExit("session not found: " + name)

def softmax(s):
    s = np.asarray(s, dtype=float); w = np.exp(s - s.max()); return w / w.sum()

# ------------------------------------------------------------------ per decision
dec, skipped = [], {"dg_no_gap_traj": 0, "no_scores": 0, "dg_pick_unscored": 0, "in_reset_window": 0, "outside_episode": 0}
for sess in sorted(set(e["session"] for e in EP)):
    d = find_session(sess)
    eps = sorted([e for e in EP if e["session"] == sess], key=lambda e: float(e["reset_sim_time"]))
    starts = np.array([float(e["reset_sim_time"]) for e in eps]); ends = np.array([float(e["end_sim_time"]) for e in eps])
    samples = il_bags.load_samples(d)
    print("session", sess, "samples", len(samples), flush=True)
    for s in samples:
        t = il_bags.stamp(s.header.stamp)
        k = np.searchsorted(starts, t, side="right") - 1
        if k < 0 or t >= ends[k]:
            skipped["outside_episode"] += 1; continue
        if s.in_reset_window:
            skipped["in_reset_window"] += 1; continue
        if s.dg_pick_idx < 0:
            skipped["dg_no_gap_traj"] += 1; continue
        sc = [(i, c) for i, c in enumerate(s.candidates) if math.isfinite(c.model_score)]
        if not sc:
            skipped["no_scores"] += 1; continue
        pos = [i for i, _ in sc]
        if s.dg_pick_idx not in pos:
            skipped["dg_pick_unscored"] += 1; continue
        p = softmax([c.model_score for _, c in sc])
        a = int(np.argmax(p)); j = pos.index(s.dg_pick_idx)
        e = eps[k]; key = ("silverbolt_ff0_nodyn", e["stage"], int(e["episode"]))
        tr = tracks[key]; t_rel = t - starts[k]
        f = int(np.clip(np.searchsorted(tr["t"], t_rel), 0, len(tr["t"]) - 1))
        dist = np.hypot(tr["peds"][f, :, 0] - tr["robot"][f, 0], tr["peds"][f, :, 1] - tr["robot"][f, 1])
        min_ped = float(np.nanmin(dist)) if tr["t"][f] >= T_MIN_TRACK and np.isfinite(dist).any() else float("nan")
        dec.append(dict(stage=e["stage"], episode=int(e["episode"]), sim_time=round(t, 3), t=round(t_rel, 3),
                        n_candidates=len(s.candidates), n_scored=len(sc), dg_pick_idx=s.dg_pick_idx,
                        model_argmax_idx=pos[a], p_dg=float(p[j]), p_argmax=float(p[a]), agree=int(a == j),
                        dg_cost_dg_pick=float(s.candidates[s.dg_pick_idx].dg_cost),
                        dg_cost_argmax=float(s.candidates[pos[a]].dg_cost),
                        argmax_dg_cost_inf=int(math.isinf(s.candidates[pos[a]].dg_cost)),
                        min_ped_m=round(min_ped, 3)))
print("decisions", len(dec), "skipped", skipped, flush=True)

# windows: pre-contact = [contact t - 3 s, contact t); others = 3 s tiles from reset, not overlapping any
# [contact t - 3 s, contact t_end]; "near" = a track frame (t >= 0.7 s) with a ped centre within 1.5 m
for r in dec:
    r["pre_contact"] = ""; r["window"] = ""
    for c in contacts.get((r["stage"], r["episode"]), []):
        if float(c["t"]) - WIN <= r["t"] < float(c["t"]):
            r["pre_contact"] = "c%s" % c["contact"]
win_near = {}
for e in EP:
    key = (e["stage"], int(e["episode"]))
    tr = tracks[("silverbolt_ff0_nodyn",) + key]
    dist = np.nanmin(np.hypot(tr["peds"][:, :, 0] - tr["robot"][:, None, 0], tr["peds"][:, :, 1] - tr["robot"][:, None, 1]), axis=1)
    ok = tr["t"] >= T_MIN_TRACK
    dur = float(e["end_sim_time"]) - float(e["reset_sim_time"])
    for w in range(int(math.ceil(dur / WIN))):
        a, b = w * WIN, (w + 1) * WIN
        if any(a < float(c["t_end"]) and b > float(c["t"]) - WIN for c in contacts.get(key, [])):
            continue
        m = ok & (tr["t"] >= a) & (tr["t"] < b)
        win_near[key + (w,)] = bool(m.any() and np.nanmin(dist[m]) <= PED_NEAR)
for r in dec:
    w = int(r["t"] // WIN); k = (r["stage"], r["episode"], w)
    if not r["pre_contact"] and k in win_near:
        r["window"] = "w%d%s" % (w, "_near" if win_near[k] else "")

with open(os.path.join(out_dir, "decisions.csv"), "w", newline="") as f:
    wr = csv.DictWriter(f, fieldnames=list(dec[0])); wr.writeheader(); wr.writerows(dec)

# ------------------------------------------------------------------ per (stage, episode)
def summ(ds, tag):
    if not ds:
        return {tag + "decisions": 0, tag + "agree_rate": "", tag + "median_p_dg": ""}
    return {tag + "decisions": len(ds), tag + "agree_rate": round(np.mean([x["agree"] for x in ds]), 3),
            tag + "median_p_dg": round(float(np.median([x["p_dg"] for x in ds])), 3)}

def extra(ds):
    dis = [x for x in ds if not x["agree"]]
    return {"mean_n_scored": round(np.mean([x["n_scored"] for x in ds]), 2) if ds else "",
            "frac_n_scored_1": round(np.mean([x["n_scored"] == 1 for x in ds]), 3) if ds else "",
            "disagree_argmax_dg_inf": round(np.mean([x["argmax_dg_cost_inf"] for x in dis]), 3) if dis else ""}

order = {"v%d" % i: i for i in range(2, 12)}
table = []
for e in sorted(EP, key=lambda e: (order[e["stage"]], int(e["episode"]))):
    key = (e["stage"], int(e["episode"]))
    ds = [x for x in dec if (x["stage"], x["episode"]) == key]
    row = dict(stage=key[0], episode=key[1], result=e["result"], contacts=e["contacts"])
    row.update(summ(ds, "")); row.update(extra(ds))
    row.update(summ([x for x in ds if x["pre_contact"]], "pre3s_"))
    row.update(summ([x for x in ds if x["n_scored"] >= 3], "ge3_"))
    row.update(summ(ds if int(e["contacts"]) == 0 else [], "noncontact_ep_"))
    table.append(row)
pooled = [("ALL", dec), ("contact_eps", [x for x in dec if (x["stage"], x["episode"]) in contacts]),
          ("noncontact_eps", [x for x in dec if (x["stage"], x["episode"]) not in contacts])]
for name, ds in pooled:
    row = dict(stage=name, episode="", result="", contacts=sum(len(contacts.get((e["stage"], int(e["episode"])), [])) for e in EP
                                                               if name == "ALL" or ((e["stage"], int(e["episode"])) in contacts) == (name == "contact_eps")))
    row.update(summ(ds, "")); row.update(extra(ds))
    row.update(summ([x for x in ds if x["pre_contact"]], "pre3s_"))
    row.update(summ([x for x in ds if x["n_scored"] >= 3], "ge3_"))
    row.update(summ([x for x in ds if (x["stage"], x["episode"]) not in contacts], "noncontact_ep_"))
    table.append(row)
with open(os.path.join(out_dir, "agreement.csv"), "w", newline="") as f:
    wr = csv.DictWriter(f, fieldnames=list(table[0])); wr.writeheader(); wr.writerows(table)

# ------------------------------------------------------------------ per contact
def conf(x):  # what the clips showed: DG pick <= 20 %, model >= 75 % on another gap
    return (not x["agree"]) and x["p_dg"] <= 0.2 and x["p_argmax"] >= 0.75

pc = []
for (stage, ep), cs in sorted(contacts.items(), key=lambda kv: order[kv[0][0]]):
    for c in cs:
        ds = [x for x in dec if (x["stage"], x["episode"]) == (stage, ep) and x["pre_contact"] == "c%s" % c["contact"]]
        dis = [x for x in ds if not x["agree"]]
        last1 = [x for x in ds if x["t"] >= float(c["t"]) - 1.0]
        pc.append(dict(stage=stage, episode=ep, contact_t=c["t"], decisions=len(ds),
                       agree_rate=round(np.mean([x["agree"] for x in ds]), 3) if ds else "",
                       median_p_dg=round(float(np.median([x["p_dg"] for x in ds])), 3) if ds else "",
                       median_p_argmax=round(float(np.median([x["p_argmax"] for x in ds])), 3) if ds else "",
                       frac_p_dg_le_0p2=round(np.mean([x["p_dg"] <= 0.2 for x in ds]), 3) if ds else "",
                       frac_confident_disagree=round(np.mean([conf(x) for x in ds]), 3) if ds else "",
                       mean_n_scored=round(np.mean([x["n_scored"] for x in ds]), 2) if ds else "",
                       disagree_argmax_dg_inf=round(np.mean([x["argmax_dg_cost_inf"] for x in dis]), 3) if dis else "",
                       last1s_agree_rate=round(np.mean([x["agree"] for x in last1]), 3) if last1 else "",
                       last1s_median_p_dg=round(float(np.median([x["p_dg"] for x in last1])), 3) if last1 else ""))
with open(os.path.join(out_dir, "per_contact.csv"), "w", newline="") as f:
    wr = csv.DictWriter(f, fieldnames=list(pc[0])); wr.writeheader(); wr.writerows(pc)

# ------------------------------------------------------------------ pooled test
def groups(min_scored):
    A = [x for x in dec if x["pre_contact"] and x["n_scored"] >= min_scored]
    B = [x for x in dec if x["window"].endswith("_near") and x["n_scored"] >= min_scored]
    return A, B

def wgroup(ds, key):
    g = {}
    for x in ds: g.setdefault((x["stage"], x["episode"], x[key]), []).append(x)
    return g

lines, prow = [], []
for min_scored in (1, 2, 3):
    A, B = groups(min_scored)
    if not A or not B: continue
    pa, pb = [x["p_dg"] for x in A], [x["p_dg"] for x in B]
    mw = stats.mannwhitneyu(pa, pb, alternative="two-sided")
    aa, ab = sum(x["agree"] for x in A), sum(x["agree"] for x in B)
    fo, fp = stats.fisher_exact([[aa, len(A) - aa], [ab, len(B) - ab]])
    # window level (decisions within a 3 s window are ~30 strongly correlated ticks): one value per window
    gA, gB = wgroup(A, "pre_contact"), wgroup(B, "window")
    wa = [np.median([x["p_dg"] for x in v]) for v in gA.values()]; wb = [np.median([x["p_dg"] for x in v]) for v in gB.values()]
    ra = [np.mean([x["agree"] for x in v]) for v in gA.values()]; rb = [np.mean([x["agree"] for x in v]) for v in gB.values()]
    mw_w = stats.mannwhitneyu(wa, wb, alternative="two-sided"); mw_r = stats.mannwhitneyu(ra, rb, alternative="two-sided")
    pct = float(np.mean([v <= np.max(wa) for v in wb]))
    for name, ds, ww, rr in (("pre_contact_3s", A, wa, ra), ("other_3s_ped_within_1.5m", B, wb, rb)):
        prow.append(dict(min_scored=min_scored, group=name, windows=len(ww), decisions=len(ds),
                         agree_rate=round(np.mean([x["agree"] for x in ds]), 3),
                         median_p_dg=round(float(np.median([x["p_dg"] for x in ds])), 3),
                         mean_p_dg=round(float(np.mean([x["p_dg"] for x in ds])), 3),
                         frac_p_dg_le_0p2=round(np.mean([x["p_dg"] <= 0.2 for x in ds]), 3),
                         frac_confident_disagree=round(np.mean([conf(x) for x in ds]), 3),
                         win_median_of_median_p_dg=round(float(np.median(ww)), 3),
                         win_median_agree_rate=round(float(np.median(rr)), 3),
                         mw_p_dec=mw.pvalue, fisher_p_dec=fp, fisher_odds_ratio=fo,
                         mw_p_win_p_dg=mw_w.pvalue, mw_p_win_agree=mw_r.pvalue,
                         frac_other_win_median_le_max_pre=round(pct, 3)))
with open(os.path.join(out_dir, "pooled.csv"), "w", newline="") as f:
    wr = csv.DictWriter(f, fieldnames=list(prow[0])); wr.writeheader(); wr.writerows(prow)
with open(os.path.join(out_dir, "skipped.txt"), "w") as f:
    f.write("decisions %d\nskipped samples %s\n" % (len(dec), skipped))
print("wrote", out_dir)
