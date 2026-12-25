# T047 (jazz): score_t038.py shortens stage names containing v6/v11; regroup the scored CSVs by scenario file (stage = scenario
# without .json) and renumber episodes 0..2 per stage, as T046 did. usage: python3 regroup_t047.py <scored_dir> <out_dir> <run>
import csv, collections, sys, os
S, O, RUN = sys.argv[1:4]; os.makedirs(O, exist_ok=True)
E = list(csv.DictReader(open(f"{S}/episodes_{RUN}.csv"))); k = collections.Counter(); m = {}
for e in sorted(E, key=lambda e: int(e["session_episode"])):
    e["stage"] = e["scenario"].replace(".json", ""); e["episode"] = str(k[e["stage"]]); k[e["stage"]] += 1
    m[e["session_episode"]] = (e["stage"], e["episode"])
w = csv.DictWriter(open(f"{O}/episodes_{RUN}.csv", "w"), fieldnames=list(E[0].keys())); w.writeheader(); w.writerows(E)
C = list(csv.DictReader(open(f"{S}/contacts_{RUN}.csv")))
for c in C: c["stage"], c["episode"] = m[c["session_episode"]]
w = csv.DictWriter(open(f"{O}/contacts_{RUN}.csv", "w"), fieldnames=list(C[0].keys())); w.writeheader(); w.writerows(C)
print(dict(k))
