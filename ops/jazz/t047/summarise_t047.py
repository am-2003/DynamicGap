# T047 (jazz): per-stage summary of a score_t038 episodes CSV (regrouped by scenario). usage: python3 summarise_t047.py episodes.csv
import csv, sys, collections
E = list(csv.DictReader(open(sys.argv[1]))); st = collections.OrderedDict()
for e in E: st.setdefault(e["stage"], []).append(e)
print("| # | stage | contact eps /3 | contacts | min dist m | results | mean time s |"); print("|---|---|---|---|---|---|---|")
tot = [0, 0, 0]
for i, (s, es) in enumerate(st.items(), 1):
    ce = sum(int(e["contacts"]) > 0 for e in es); nc = sum(int(e["contacts"]) for e in es)
    md = min(float(e["min_ped_m"]) for e in es); r = collections.Counter(e["result"] for e in es)
    tot[0] += ce; tot[1] += nc; tot[2] += len(es)
    print(f"| {i} | {s} | {ce}/{len(es)} | {nc} | {md:.2f} | {' '.join(f'{k} {v}' for k, v in sorted(r.items()))} | {sum(float(e['duration_s']) for e in es)/len(es):.1f} |")
print(f"\n**Overall: {tot[0]} of {tot[2]} episodes with contact ({100*tot[0]/tot[2]:.0f}%), {tot[1]} contacts.**")
