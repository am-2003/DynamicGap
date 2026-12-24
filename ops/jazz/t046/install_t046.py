# T046 (jazz): copy the generated scenarios into gru_learn/scenarios (refuse to overwrite) and write the suite with a header.
# usage (container): python3 install_t046.py <gen_dir> <suite_name> [stage numbers to include, default all, in order]
import sys, os, json, shutil, yaml
G, SUITE = sys.argv[1], sys.argv[2]
SC = "/root/arena_ws/src/arena/simulation-setup/worlds/gru_learn/scenarios/"
SU = "/root/arena_ws/src/arena/arena-rosnav/arena_bringup/configs/benchmark/suites/"
rows = json.load(open(os.path.join(G, "_summary.json")))
sp = SU + SUITE + ".yaml"
assert not os.path.exists(sp), sp
for r in rows:
    assert not os.path.exists(SC + r["name"] + ".json"), r["name"]
for r in rows:
    shutil.copy(os.path.join(G, r["name"] + ".json"), SC + r["name"] + ".json")
hdr = ["# %s (T046 jazz, 2026-12-24): amended 10-stage suite, v6/v11-like collision stages + 3 stages grown from T045 drafts." % SUITE,
       "# Conditions as the best_case suites: gru_learn open map, 50 peds, waypoint_mode as the source generator, VMAX 0.25,",
       "# goal fg3 (no ped spawn/waypoint within 3 m of the goal, goal moved along the robot's route), route 12-16 m,",
       "# peds scattered (v6/v11: seeded 1 m jitter, recorded-contact peds kept; drafts: route_scatter fill), robot >= 1 m from peds.",
       "# Generator: ops/jazz/t046/make_amended_t046.py (each json's _comment gives the details). 5 episodes, 120 s timeout.",
       "# Stages:"]
for i, r in enumerate(rows, 1):
    c = r["comment"].split(": ", 1)[1].split(" Kept")[0]
    hdr.append("#  %d. %s (%d peds, %.1f m, source %s): %s" % (i, r["name"], r["peds"], r["route_m"], r["src"], c))
stages = [{"name": r["name"], "episodes": 5, "robot": "rto", "map": "gru_learn", "tm_robots": "scenario", "tm_obstacles": "scenario",
           "timeout": 120.0, "config": {"SCENARIO": {"file": r["name"] + ".json"}}} for r in rows]
open(sp, "w").write("\n".join(hdr) + "\n" + yaml.safe_dump({"stages": stages}, sort_keys=False))
print("wrote", sp, len(stages), "stages")
