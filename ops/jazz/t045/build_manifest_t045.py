# T045 (jazz): one manifest of every contact (62) with the session it came from.
# usage: python3 build_manifest_t045.py <ops_root> <out_csv>
import csv, sys, os
ops, out = sys.argv[1], sys.argv[2]
S = {
    "jazz_ff0": "/root/il_data/ewan_replicate_1222/il_gap_selection/dgap_26-12-22_20-36-14_ewan_50ped_daniel_v2",
    "sun_ff03": "/root/share/ewan_replicate_sunstreaker/ewan_daniel_v3v11/il_gap_selection/dgap_26-12-23_08-52-03_ewan_50ped_daniel_v3",
    "sun_ff0": "/root/share/ewan_replicate_sunstreaker/ewan_daniel_noncomp/il_gap_selection/dgap_26-12-23_10-22-09_ewan_50ped_daniel_v2",
    "jazz_ff0_rec": "/root/il_data/ewan_v6v11_rec/il_gap_selection/dgap_26-12-23_16-01-28_ewan_50ped_daniel_v6",
    "jazz_bestcase_nodyn": "/root/il_data/bestcase_nodyn_rec/il_gap_selection/dgap_26-12-24_10-34-47_il_crowd_v5a_035p_mixed_edge_2",
}
SRC = [("t029", "silverbolt/t029/contacts_all.csv"), ("t040", "jazz/ewan_v6v11_rec/contacts_jazz_ff0_rec.csv"),
       ("t044", "jazz/bestcase_nodyn/contacts_jazz_bestcase_nodyn.csv"),
       ("t032", "silverbolt/bestcase_nodyn/contacts_silverbolt_bestcase_nodyn.csv")]
F = ["cid", "src", "run", "stage", "episode", "session_episode", "contact", "t", "t_end", "length_s", "ped_id",
     "other_peds", "min_m", "robot_speed_at_start", "ped_speed_at_min", "session"]
rows = []
for src, p in SRC:
    for r in csv.DictReader(open(os.path.join(ops, p))):
        r = dict(r); r["src"] = src; r["session"] = S.get(r["run"], "no bag")
        r["cid"] = "%s_%s_ep%02d_c%s" % (r["run"], r["stage"], int(r["episode"]), r["contact"])
        rows.append({k: r.get(k, "") for k in F})
with open(out, "w") as f:
    w = csv.DictWriter(f, fieldnames=F); w.writeheader(); w.writerows(rows)
print(len(rows), "contacts")
