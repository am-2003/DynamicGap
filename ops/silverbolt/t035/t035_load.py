"""T035: load the summer run dgap_26-06-06_ped_50_3 (sunstreaker) into memory.

The recorder's time column is str(secs)+zero-padded nsecs read as a float: v/1e10 = 120.04 means
sim 120.4 s, so t = floor(v/1e10) + 10*frac(v/1e10). All gru_learn_scenario_N folders are appended to
until the end of the session; gru_learn_scenario_2/rto holds every episode (0-49).
"""
import ast
import csv
import math
import os

csv.field_size_limit(10 ** 9)
SESSION = os.path.expanduser("~/il_share/t035/session")
FULL = os.path.join(SESSION, "dgap/gru_learn_scenario_2/rto")


def dec_t(v):
    x = float(v) / 1e10
    s = math.floor(x)
    return s + (x - s) * 10.0


def load(folder=FULL):
    def rows(name):
        with open(os.path.join(folder, name + ".csv")) as f:
            return list(csv.reader(f))[1:]
    ep = rows("episode")
    od = rows("odom")
    pd = rows("pedsim_agents_data")
    sg = rows("start_goal")
    out = []
    for i in range(len(ep)):
        t = dec_t(ep[i][0])
        o = ast.literal_eval(od[i][1])
        peds = ast.literal_eval(pd[i][1])
        out.append({
            "t": t, "ep": int(ep[i][1]),
            "x": o["position"][0], "y": o["position"][1], "v": o["velocity"],
            "start": ast.literal_eval(sg[i][1]), "goal": ast.literal_eval(sg[i][2]),
            "peds": {a["id"]: a for a in peds},
        })
    return out


def episodes(samples):
    eps = {}
    for s in samples:
        eps.setdefault(s["ep"], []).append(s)
    return eps
