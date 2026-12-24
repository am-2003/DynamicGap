"""T035: behaviour metrics for one 30 s episode (pure python; used on the reproduction bags and on the summer run).

odom: [(t, x, y)] (t in s from the episode reset), peds: [(t, [(x, y, vx, vy), ...])], goal (x, y).
Definitions (same for both):
- min_ped_m: smallest robot-to-ped centre distance; contacts: runs of <= 0.55 m separated by > 0.5 s (T016 rule)
- t_ge3_within_1p5_s: time with >= 3 peds within 1.5 m (each ped frame counts until the next one)
- progress_m / progress_15s_m: goal distance at start minus goal distance at the end / at 15 s
- max_n3: most peds within 3 m at once
- robot speed: displacement over the last 0.5 s
- 'closing' ped: within 3 m and radial speed toward the robot < -0.1 m/s; side by bearing relative to the
  robot->goal direction: front +-45 deg, back beyond +-135 deg, left / right otherwise
- boxed_stop_s: longest run with the robot stopped (moved < 0.15 m over the last 1 s; odom jitters ~0.1 m), >= 3 peds within 1.5 m and closing peds on opposite
  sides (front+back or left+right)
- reversals: robot motion direction turns > 120 deg within 1.2 s (both speeds > 0.2 m/s) while >= 2 peds are
  within 2 m in the +-60 deg cone toward the goal (backing out of a blocked pocket)
Behaviour flags:
- trapped: progress_15s_m < 5 and t_ge3_within_1p5_s >= 2   (summer: 3.9 m in 15 s)
- dense: max_n3 >= 10                                          (summer: 12)
- boxed_in: boxed_stop_s >= 0.8                                (summer: ~1 s stop with 5 peds within 1.5 m)
- dead_end: reversals >= 1
"""
import bisect
import math


def _ang(a, b):
    return abs((a - b + math.pi) % (2 * math.pi) - math.pi)


def metrics(odom, peds, goal, t_end=30.0):
    odom = [o for o in odom if o[0] <= t_end]
    peds = [p for p in peds if p[0] <= t_end and p[1]]
    ot = [o[0] for o in odom]

    def pose(t):
        i = max(0, bisect.bisect_right(ot, t) - 1)
        return odom[i]

    def motion(t, win=0.5):
        a, b = pose(t - win), pose(t)
        dt = max(1e-3, b[0] - a[0])
        return math.hypot(b[1] - a[1], b[2] - a[2]) / dt, math.atan2(b[2] - a[2], b[1] - a[1])

    def gd(o):
        return math.hypot(goal[0] - o[1], goal[1] - o[2])

    dmin, t3, max_n3 = 9e9, 0.0, 0
    runs, last = [], -9.0
    box_run = box_best = 0.0
    rev_n, rev_last = 0, -9.0
    for k, (t, P) in enumerate(peds):
        dt = (peds[k + 1][0] - t) if k + 1 < len(peds) else 0.0
        o = pose(t)
        rx, ry = o[1], o[2]
        gdir = math.atan2(goal[1] - ry, goal[0] - rx)
        n15 = n3 = front2 = 0
        sides = set()
        dk = 9e9
        for (x, y, vx, vy) in P:
            dx, dy = x - rx, y - ry
            d = math.hypot(dx, dy)
            dk = min(dk, d)
            n15 += d < 1.5
            n3 += d < 3.0
            if d < 3.0:
                rel = (math.atan2(dy, dx) - gdir + math.pi) % (2 * math.pi) - math.pi
                if d < 2.0 and abs(rel) < math.pi / 3:
                    front2 += 1
                if (vx * dx + vy * dy) / max(d, 1e-3) < -0.1:
                    sides.add("F" if abs(rel) < math.pi / 4 else "B" if abs(rel) > 3 * math.pi / 4 else
                              "L" if rel > 0 else "R")
        dmin = min(dmin, dk)
        if dk <= 0.55:
            if t - last > 0.5:
                runs.append(t)
            last = t
        max_n3 = max(max_n3, n3)
        if n15 >= 3:
            t3 += dt
        sp, hd = motion(t)
        sp1, _ = motion(t, 1.0)
        opp = {"F", "B"} <= sides or {"L", "R"} <= sides
        if sp1 < 0.15 and n15 >= 3 and opp:
            box_run += dt
            box_best = max(box_best, box_run)
        else:
            box_run = 0.0
        sp0, hd0 = motion(t - 1.2)
        if t >= 1.7 and sp > 0.2 and sp0 > 0.2 and _ang(hd, hd0) > 2.1 and front2 >= 2 and t - rev_last > 2.0:
            rev_n += 1
            rev_last = t
    g0, g1 = gd(odom[0]), gd(odom[-1])
    g15 = gd(pose(15.0))
    m = dict(min_ped_m=round(dmin, 3), contacts=len(runs), t_ge3_within_1p5_s=round(t3, 1),
             progress_m=round(g0 - g1, 2), progress_15s_m=round(g0 - g15, 2), goal_dist_end_m=round(g1, 2),
             max_n3=max_n3, boxed_stop_s=round(box_best, 1), reversals=rev_n)
    m["trapped"] = int(m["progress_15s_m"] < 5 and m["t_ge3_within_1p5_s"] >= 2)
    m["dense"] = int(max_n3 >= 10)
    m["boxed_in"] = int(box_best >= 0.8)
    m["dead_end"] = int(rev_n >= 1)
    return m
