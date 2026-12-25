# T047 (jazz): build the merged 25-stage suite amended_v6v11_canon_1224 and its two part files.
# usage: python3 make_merged_t047.py <scenario_dir> <out_dir>
# Stages: groups 1-5 as in ops/jazz/tasks/T047; 3 episodes each; peds ascending within each group (stable: ties keep task order).
import sys, os, json, hashlib, yaml
S, OUT = sys.argv[1], sys.argv[2]
NAME = "amended_v6v11_canon_1224"
T046 = ["amended_1224_1_startcrowd_v6", "amended_1224_2_midcross_v6", "amended_1224_3_latecross_v6", "amended_1224_4_turncross_v6",
        "amended_1224_5_nwstream_v11", "amended_1224_6_cornerstop_v11", "amended_1224_7_swcross_v11",
        "amended_1224_8_crossstream_v4bc7", "amended_1224_9_pinned_v4bc7", "amended_1224_10_boxedin_bc4v3bc8"]
# (stage name, scenario file, timeout, source)
G = [
    [(n, n + ".json", 120.0, "T046 amended_v6v11_1224.yaml (jazz, ops/jazz/t046)") for n in T046],
    [(n, n + ".json", 15.0, "T045 draft, reproduced a contact (ops/jazz/t045, t045_collision_drafts.yaml timeout)") for n in
     ["col_headon_v6_1", "col_samedir_v11_1", "col_stopped_v11_1", "col_crowdcross_v11_2", "col_singlecross_v6_2", "col_singlecross_bc5_1"]],
    [("dean_clusters_6x4_tight_sp0.65_v7_nogroups", "dean_clusters_6x4_tight_sp0.65_v7_nogroups.json", 120.0,
      "Dean's v7 without groups (silverbolt T036, ops/silverbolt/t034)")],
    [(n, n + ".json", 30.0, "summer canonical (silverbolt T035, gtonedrive:canonical_summer_video/scenarios/)") for n in
     ["canon_summer_2500_trapped", "canon_summer_2658_dense", "canon_summer_3533_dead_end"]],
    [("il_crowd_v5a_035p_mixed_edge_1", "il_crowd_v5a_035p_mixed_edge_1.json", 120.0, None),
     ("il_crowd_v5b_035p_route_scatter_0", "il_crowd_v5b_035p_route_scatter_0.json", 120.0, None),
     ("il_crowd_v5b_035p_route_scatter_1", "il_crowd_v5b_035p_route_scatter_1.json", 120.0, None),
     ("il_crowd_v1_050p_mixed_0_lite_fg3", "il_crowd_v1_050p_mixed_0_lite_fg3.json", 110.0, None),
     ("il_eval_v11_50ped_bottom_left_fg3", "0_50ped_middle_start_v11_fg3.json", 110.0, None)],
]
G[4] = [(a, b, c, "best_case_MGS_scenarios_1221_v5 stage with contacts (v5 timeout)") for a, b, c, _ in G[4]]
GN = ["T046 amended v6/v11 stages", "T045 drafts that reproduced a contact", "Dean v7 without groups", "summer canonical",
      "best_case_MGS_scenarios_1221_v5 stages with contacts"]


def peds(f):
    return len(json.load(open(os.path.join(S, f)))["obstacles"]["dynamic"])


def md5(f):
    return hashlib.md5(open(os.path.join(S, f), "rb").read()).hexdigest()


groups = [sorted([(n, f, t, src, peds(f)) for n, f, t, src in g], key=lambda r: r[4]) for g in G]


def write(name, gidx, title):
    hdr = ["# %s (T047 jazz, 2026-12-24): %s" % (name, title),
           "# Built by ops/jazz/t047/make_merged_t047.py. gru_learn, 3 episodes per stage, peds ascending within each group",
           "# (RViz stale circles); ties keep the task order. Run setup (T044/T046/T037): DynamicGap, static-map global planner,",
           "# ff 0, VMAX 0.25, projop off, shadow labels. Stages (peds, timeout, scenario md5, source):"]
    stages, k = [], 0
    for gi in gidx:
        hdr.append("# group %d: %s" % (gi + 1, GN[gi]))
        for n, f, t, src, p in groups[gi]:
            k += 1
            hdr.append("#  %2d. %s (%d peds, %g s, %s, md5 %s): %s" % (k, n, p, t, f, md5(f)[:8], src))
            stages.append({"name": n, "episodes": 3, "robot": "rto", "map": "gru_learn", "tm_robots": "scenario",
                           "tm_obstacles": "scenario", "timeout": t, "config": {"SCENARIO": {"file": f}}})
    p = os.path.join(OUT, name + ".yaml")
    assert not os.path.exists(p), p
    open(p, "w").write("\n".join(hdr) + "\n" + yaml.safe_dump({"stages": stages}, sort_keys=False))
    print("wrote", p, len(stages), "stages")


write(NAME, [0, 1, 2, 3, 4], "merged 25-stage suite (T046 10 + T045 drafts 6 + Dean v7 1 + summer canonical 3 + best_case v5 5)")
write(NAME + "_part_jazz", [0], "part run on jazz = group 1 of %s (T046's 10 stages)" % NAME)
write(NAME + "_part_silverbolt", [1, 2, 3, 4], "part run on silverbolt (T037) = groups 2-5 of %s (15 stages)" % NAME)
with open(os.path.join(OUT, NAME + "_scenarios.md5"), "w") as m:
    for g in groups:
        for n, f, t, src, p in g:
            m.write("%s  %s\n" % (md5(f), f))
print(open(os.path.join(OUT, NAME + "_scenarios.md5")).read())
