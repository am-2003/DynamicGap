# T045 (jazz): assign a collision type to every contact -> contacts_categorised.csv
# Inputs: features_t045.csv (bag contacts), proxy_nobag_t045.csv (silverbolt no-dyn, jazz ped proxy),
# and the 3 silverbolt T032 contacts read off their clips by eye (MANUAL below).
# Types (rules applied in this order):
#   T5 stopped:  robot speed at contact start < 0.2 m/s (it braked/hesitated; the ped walks into it)
#   T3 head-on:  ped heading vs robot heading (mean velocities over contact-2.5..-0.5 s) >= 135 deg
#   T4 same-dir: < 45 deg (ped walking the same way: robot turns/cuts into it, or it catches the robot)
#   T1 crowd crossing: 45..135 deg and (>= 3 peds within 1.5 m at contact or boxed in during the 3 s before)
#   T2 single crossing: 45..135 deg, sparse (<= 2 peds within 1.5 m, not boxed in)
import csv, os
here = os.path.dirname(os.path.abspath(__file__))
TYPES = {"T1": "crowd crossing (squeeze through a crossing stream)", "T2": "single ped crossing at speed (side cut-in)",
         "T3": "head-on", "T4": "same-direction ped (robot turns/cuts into it, or ped catches up)",
         "T5": "robot stopped/hesitating, ped walks into it"}
ENV = {"il_crowd_v5a_035p_mixed_edge_1": "bc3", "il_crowd_v5b_035p_route_scatter_0": "bc4",
       "il_crowd_v5b_035p_route_scatter_1": "bc5", "il_crowd_v1_050p_mixed_0_lite_fg3": "bc7",
       "il_eval_v11_50ped_bottom_left_fg3": "bc8"}
MANUAL = {  # T032 (no bag, no path): from the clip frames (nobag_frames/*_tile.jpg) and the contact CSV
    "silverbolt_bestcase_nodyn_il_crowd_v1_050p_mixed_0_lite_fg3_ep01_c1":
        ("T5", "clip: robot 0.10 m/s at the edge of the big crowd, ped walks into it; SWITCH 222->227 in ~2.5 s"),
    "silverbolt_bestcase_nodyn_il_crowd_v1_050p_mixed_0_lite_fg3_ep03_c1":
        ("T1", "clip: robot 0.65 m/s heading into a dense diagonal ped stream ahead-right; SWITCH 506->511"),
    "silverbolt_bestcase_nodyn_il_eval_v11_50ped_bottom_left_fg3_ep03_c1":
        ("T3", "clip: robot 0.75 m/s south along the plan, agent23 walks up the plan at it; SWITCH 849->852"),
    "silverbolt_bestcase_nodyn_il_eval_v11_50ped_bottom_left_fg3_ep03_c2": ("T3", "same ped (agent23), 1 s later"),
    "silverbolt_bestcase_nodyn_il_eval_v11_50ped_bottom_left_fg3_ep03_c3": ("T3", "same ped (agent23), 2 s later"),
}
SW_CLIP = {  # SWITCH counter read off the silverbolt t025/t027 clips (frame ~3 s before -> contact)
    "silverbolt_ff0_nodyn_v11_ep00_c1": "2 (clip 808->810)", "silverbolt_ff0_nodyn_v11_ep02_c1": "6 (clip 887->893)",
    "silverbolt_ff0_nodyn_v3_ep03_c1": "2 (clip 333->335)", "silverbolt_ff0_nodyn_v4_ep03_c1": "5 (clip 655->660)",
    "silverbolt_ff0_nodyn_v6_ep00_c1": "~4 (clip 97x->978)",
    "silverbolt_bestcase_nodyn_il_crowd_v1_050p_mixed_0_lite_fg3_ep01_c1": "5 (clip 222->227)",
    "silverbolt_bestcase_nodyn_il_crowd_v1_050p_mixed_0_lite_fg3_ep03_c1": "5 (clip 506->511)",
    "silverbolt_bestcase_nodyn_il_eval_v11_50ped_bottom_left_fg3_ep03_c1": "3 (clip 849->852)"}


def f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def classify(r):
    rs, rel = f(r.get("robot_speed")), f(r.get("rel_heading_window_deg"))
    n15, box = f(r.get("peds_1p5m")) or 0, f(r.get("boxed_in_3s")) or 0
    if rs is not None and rs < 0.2:
        return "T5"
    if rel is None:
        return "T5"
    if abs(rel) >= 135:
        return "T3"
    if abs(rel) < 45:
        return "T4"
    return "T1" if (n15 >= 3 or box) else "T2"


feat = list(csv.DictReader(open(os.path.join(here, "features_t045.csv"))))
prox = {r["cid"]: r for r in csv.DictReader(open(os.path.join(here, "proxy_nobag_t045.csv")))}
out = []
for r in feat:
    r = dict(r); c = r["cid"]
    r["env"] = ENV.get(r["stage"], r["stage"])
    if r["bag"] == "yes":
        r["data"] = "bag"; r["type"] = classify(r); r["note"] = ""
    elif c in prox:
        p = prox[c]; r.update({k: v for k, v in p.items() if k != "cid"})
        r["data"] = "no bag: robot = silverbolt track (t029 npz), peds = jazz_ff0 same stage ep0 at same t"
        r["type"] = classify(r); r["gap_switches_3s"] = SW_CLIP.get(c, "n/a")
        r["note"] = "proxy ped %s m from robot at contact (silverbolt min %s m)" % (p["proxy_ped_to_robot_m"], p["silverbolt_min_ped_m_at_t"])
        if float(p["proxy_ped_to_robot_m"]) > 1.0:
            r["note"] += "; proxy weak, type also from clip"
    else:
        r["data"] = "no bag: clip + contact CSV only"; r["type"], r["note"] = MANUAL[c]
        r["gap_switches_3s"] = SW_CLIP.get(c, "n/a")
    r["type_name"] = TYPES[r["type"]]
    out.append(r)
first = ["cid", "env", "run", "src", "stage", "episode", "contact", "t", "length_s", "min_m", "ped_id", "type", "type_name",
         "approach", "data", "note"]
F = first + [k for r in out for k in r if k not in first]
F = list(dict.fromkeys(F))
with open(os.path.join(here, "contacts_categorised.csv"), "w") as fo:
    w = csv.DictWriter(fo, fieldnames=F); w.writeheader(); w.writerows(out)
import collections
C = collections.Counter((r["type"], r["run"]) for r in out)
for t in sorted(TYPES):
    print(t, TYPES[t], sum(v for (a, b), v in C.items() if a == t), {b: v for (a, b), v in C.items() if a == t})
