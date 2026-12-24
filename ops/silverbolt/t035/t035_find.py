"""T035: score each sample of the summer run for the four behaviours, inside a sim-time window.

usage: t035_find.py samples.pkl T_FROM T_TO
Per sample: robot speed (1 s window), heading of motion, n peds within 1.5 / 3 m, approaching peds within 3 m
by side (front/back/left/right relative to the robot->goal direction), 'opp' = approaching peds on opposite
sides (front+back or left+right), 'front2' = peds within 2 m in the +-60 deg cone toward the goal,
'rev' = robot motion direction turned > 120 deg within the last 1.2 s (backing out).
"""
import math
import pickle
import sys

S = pickle.load(open(sys.argv[1], "rb"))
T0, T1 = float(sys.argv[2]), float(sys.argv[3])
idx = {id(s): i for i, s in enumerate(S)}


def ped_vel(i, pid):
    a, b = S[max(0, i - 1)], S[min(len(S) - 1, i + 1)]
    if pid not in a["peds"] or pid not in b["peds"] or b["t"] <= a["t"] or a["ep"] != b["ep"]:
        return 0.0, 0.0
    pa, pb = a["peds"][pid]["position"], b["peds"][pid]["position"]
    dt = b["t"] - a["t"]
    return (pb[0] - pa[0]) / dt, (pb[1] - pa[1]) / dt


def motion(i, back=3):
    j = max(0, i - back)
    while S[j]["ep"] != S[i]["ep"]:
        j += 1
    dx, dy = S[i]["x"] - S[j]["x"], S[i]["y"] - S[j]["y"]
    dt = max(1e-3, S[i]["t"] - S[j]["t"])
    return math.hypot(dx, dy) / dt, math.atan2(dy, dx)


def angdiff(a, b):
    return abs((a - b + math.pi) % (2 * math.pi) - math.pi)


for i, s in enumerate(S):
    if not (T0 <= s["t"] <= T1) or not s["peds"]:
        continue
    sp, hd = motion(i)
    sp_prev, hd_prev = motion(max(0, i - 4))
    rev = sp > 0.2 and sp_prev > 0.2 and angdiff(hd, hd_prev) > 2.1
    g = s["goal"]
    gdir = math.atan2(g[1] - s["y"], g[0] - s["x"])
    sides = {"F": 0, "B": 0, "L": 0, "R": 0}
    n15 = n3 = front2 = 0
    for pid, a in s["peds"].items():
        dx, dy = a["position"][0] - s["x"], a["position"][1] - s["y"]
        d = math.hypot(dx, dy)
        n15 += d < 1.5
        n3 += d < 3.0
        if d >= 3.0:
            continue
        brg = math.atan2(dy, dx)
        rel = (brg - gdir + math.pi) % (2 * math.pi) - math.pi
        if d < 2.0 and abs(rel) < math.pi / 3:
            front2 += 1
        vx, vy = ped_vel(i, pid)
        radial = (vx * dx + vy * dy) / max(d, 1e-3)  # <0: closing on the robot
        if radial < -0.1:
            side = "F" if abs(rel) < math.pi / 4 else "B" if abs(rel) > 3 * math.pi / 4 else "L" if rel > 0 else "R"
            sides[side] += 1
    opp = (sides["F"] > 0 and sides["B"] > 0) or (sides["L"] > 0 and sides["R"] > 0)
    dg = math.hypot(g[0] - s["x"], g[1] - s["y"])
    print("%7.1f ep%2d (%5.2f,%5.2f) sp %.2f dg %5.2f n1.5 %d n3 %2d closing F%d B%d L%d R%d opp %d front2 %d rev %d"
          % (s["t"], s["ep"], s["x"], s["y"], sp, dg, n15, n3, sides["F"], sides["B"], sides["L"], sides["R"],
             opp, front2, rev))
