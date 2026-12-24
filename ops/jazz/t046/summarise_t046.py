# T046 (jazz): stage table from score_t038.py output + the generator summary.
# usage: python3 summarise_t046.py <episodes.csv>[,<episodes2.csv>...] <_summary.json>[,...] > results.md
import csv, json, sys, collections
E = [r for f in sys.argv[1].split(",") for r in csv.DictReader(open(f))]
S = {}
for f in sys.argv[2].split(","):
    for r in json.load(open(f)):
        S[r["name"]] = r
by = collections.OrderedDict()
for e in E:
    by.setdefault(e["stage"], []).append(e)
print("| # | stage | source / type | peds | route m | contact eps | min dist m | goals | mean time s |")
print("|---|---|---|---|---|---|---|---|---|")
tot = ce = 0
for st, es in by.items():
    s = S.get(st, {}); n = len(es); c = sum(1 for e in es if int(e["contacts"]) > 0)
    tot += n; ce += c
    res = collections.Counter(e["result"] for e in es)
    md = min(float(e["min_ped_m"]) for e in es if e["min_ped_m"])
    typ = s.get("comment", "").split(": ", 1)[-1].split(" Kept")[0].split(" Source")[0]
    typ = typ.split(" (")[0] if len(typ) > 60 else typ
    print("| %s | %s | %s | %s | %s | %d/%d | %.2f | %s | %.1f |" % (st.split("_")[2], st, typ, s.get("peds", "?"), s.get("route_m", "?"), c, n, md,
          " ".join("%s %d" % kv for kv in sorted(res.items())), sum(float(e["duration_s"]) for e in es) / n))
print("\n**Overall: %d of %d episodes with contact (%.0f%%).**" % (ce, tot, 100.0 * ce / max(1, tot)))
