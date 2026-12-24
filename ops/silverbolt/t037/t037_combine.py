# T037 silverbolt: combine run 1 (episodes 0-34; episode 35 CUT_OFF by the mbf crash is excluded) and the rest run into one 15-stage table.
# usage: python3 -I t037_combine.py <results_dir> <suite.yaml> <out_dir>
import csv, sys, os, re
D, SUITE, OUT = sys.argv[1:4]
order = re.findall(r"^- name: (\S+)", open(SUITE).read(), re.M)
rows = []
for tag in ["run1", "rest"]:
    for r in csv.DictReader(open(f"{D}/episodes_{tag}.csv")):
        r["src"] = tag; rows.append(r)
excl = [r for r in rows if r["result"] == "CUT_OFF"]
rows = [r for r in rows if r["result"] != "CUT_OFF"]
for s in order:  # stage episode index across the two runs
    for i, r in enumerate([r for r in rows if r["stage"] == s]): r["stage_ep"] = i
cons = []
for tag in ["run1", "rest"]:
    for c in csv.DictReader(open(f"{D}/contacts_{tag}.csv")): c["src"] = tag; cons.append(c)
os.makedirs(OUT, exist_ok=True)
with open(f"{OUT}/episodes_t037_combined.csv", "x") as fh:
    f = ["stage", "stage_ep", "src"] + [k for k in rows[0] if k not in ("stage", "stage_ep", "src")]
    w = csv.DictWriter(fh, fieldnames=f); w.writeheader(); [w.writerow(r) for s in order for r in rows if r["stage"] == s]
L = ["| # | stage | eps | contact eps /3 | contacts | min ped dist m | GOAL / TIMEOUT | mean time s |", "|---|---|---|---|---|---|---|---|"]
T = dict(e=0, ce=0, c=0, g=0)
for i, s in enumerate(order, 1):
    R = [r for r in rows if r["stage"] == s]
    ce = sum(int(r["contacts"]) > 0 for r in R); c = sum(int(r["contacts"]) for r in R)
    g = sum(r["result"] == "GOAL" for r in R); to = sum(r["result"] == "TIMEOUT" for r in R)
    mn = min(float(r["min_ped_m"]) for r in R); mt = sum(float(r["duration_s"]) for r in R) / len(R)
    L.append(f"| {i} | {s} | {len(R)} | {ce}/{len(R)} | {c} | {mn:.2f} | {g} / {to} | {mt:.1f} |")
    T["e"] += len(R); T["ce"] += ce; T["c"] += c; T["g"] += g
L.append(f"| | **total** | **{T['e']}** | **{T['ce']}/{T['e']} = {100*T['ce']/T['e']:.0f}%** | **{T['c']}** | | {T['g']} / {T['e']-T['g']} | |")
L.append(""); L.append("Excluded (mbf crash): " + "; ".join(f"{r['stage']} session_ep {r['session_episode']} {r['result']} {r['duration_s']} s, {r['contacts']} contacts (first {r['first_contact_s']} s)" for r in excl))
open(f"{OUT}/summary_t037.md", "x").write("\n".join(L) + "\n"); print("\n".join(L))
