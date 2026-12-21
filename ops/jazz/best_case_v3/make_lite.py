"""T028: lighter copies of scenario JSONs. Drop peds spawning within 3 m of the goal,
then random peds (seed 0) until the target count remains. Everything else unchanged."""
import json, math, random, sys, os

src_dir, dst_dir = sys.argv[1], sys.argv[2]
names = ["il_dgap_fail_v2_05", "il_dgap_fail_v2_06", "il_dgap_fail_v2_07",
         "il_snapshots_v2_06", "il_snapshots_v2_09", "il_snapshots_v2_21",
         "il_crowd_v1_050p_cross_0", "il_crowd_v1_050p_mixed_0", "il_crowd_v2_075p_scatter_1"]
print("name\torig\tgoal3m_dropped\trandom_dropped\tleft\tmin_robot_ped_m\tmin_goal_ped_m\troute_m")
for n in names:
    raw = open(os.path.join(src_dir, n + ".json")).read()
    indent = 2 if raw.startswith("{\n  \"") else 1
    d = json.loads(raw)
    r = d["robots"][0]
    s, g = r["start"], r["goal"]
    peds = d["obstacles"]["dynamic"]
    target = 40 if n == "il_crowd_v2_075p_scatter_1" else 35
    near = [p for p in peds if math.hypot(p["pos"][0] - g[0], p["pos"][1] - g[1]) < 3.0]
    keep = [p for p in peds if math.hypot(p["pos"][0] - g[0], p["pos"][1] - g[1]) >= 3.0]
    rng = random.Random(0)
    nrand = 0
    while len(keep) > target:
        keep.pop(rng.randrange(len(keep)))
        nrand += 1
    d["obstacles"]["dynamic"] = keep  # original order preserved
    dmin = min(math.hypot(p["pos"][0] - s[0], p["pos"][1] - s[1]) for p in keep)
    gmin = min(math.hypot(p["pos"][0] - g[0], p["pos"][1] - g[1]) for p in keep)
    route = math.hypot(g[0] - s[0], g[1] - s[1])
    assert dmin >= 1.0, (n, dmin)
    with open(os.path.join(dst_dir, n + "_lite.json"), "w") as f:
        json.dump(d, f, indent=indent)
        if raw.endswith("\n"):
            f.write("\n")
    print(f"{n}\t{len(peds)}\t{len(near)}\t{nrand}\t{len(keep)}\t{dmin:.2f}\t{gmin:.2f}\t{route:.1f}")
