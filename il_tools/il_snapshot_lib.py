"""Turn the state of a running simulation into a scenario JSON (gru_learn format).

No ROS imports, so it can be unit-tested and used offline. Used by il_snapshot
(the RViz button and the bag mode) and by il_crowd_moments (snapshots built
from old videos).

Scenario format (arena task generator, as in the session scenarios/ folders):
  {"robots": [{"start": [x, y, yaw], "goal": [x, y, yaw]}],
   "obstacles": {"static": [...], "dynamic": [agent, ...], "interactive": [...]}}
  agent = {"name", "pos": [x, y, 0], "type", "model", "waypoints": [[x, y, 0], ...],
           "waypoint_mode"}

Pedestrians spawn walking but facing +x and turn at up to 1 rad/s (T007), so
with lead_s > 0 each one is put lead_s seconds back along its velocity, to be
on its way when it reaches the snapshot position (robot start is moved back
the same way with robot_lead_s). waypoint_mode 1 is pedsim's RANDOM mode: the
first waypoint is visited first, then any other at random.
"""

import json
import math
import os
import time

DEFAULT_TYPE = "adult"
DEFAULT_MODEL = "person_single_circle"
DEFAULT_WAYPOINT_MODE = 1
STILL_SPEED = 0.05  # m/s below which a pedestrian counts as standing


def yaw_of(q):
    """Yaw of a quaternion with x, y, z, w attributes."""
    return math.atan2(2.0 * (q.w * q.z + q.x * q.y), 1.0 - 2.0 * (q.y * q.y + q.z * q.z))


def r3(v):
    return round(float(v), 3)


def point(x, y):
    return [r3(x), r3(y), 0.0]


def _seg_dist(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    L2 = dx * dx + dy * dy
    t = 0.0 if L2 < 1e-12 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / L2))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def next_waypoint_index(pos, vel, waypoints, dest=None, loop=True):
    """Index of the waypoint the pedestrian is heading for.

    dest (pedsim's AgentState.destination) wins when it is near a waypoint.
    Otherwise: the segment nearest to pos, and of its two ends the one the
    velocity points at (the later one when standing still)."""
    if not waypoints:
        return None
    if dest is not None and (abs(dest[0]) + abs(dest[1])) > 1e-6:
        d = [math.hypot(w[0] - dest[0], w[1] - dest[1]) for w in waypoints]
        i = min(range(len(d)), key=d.__getitem__)
        if d[i] < 1.0:
            return i
    n = len(waypoints)
    if n == 1:
        return 0
    segs = [(i, i + 1) for i in range(n - 1)] + ([(n - 1, 0)] if loop and n > 2 else [])
    a, b = min(segs, key=lambda s: _seg_dist(pos[0], pos[1], *waypoints[s[0]][:2], *waypoints[s[1]][:2]))
    vx, vy = vel
    if math.hypot(vx, vy) < STILL_SPEED:
        return b
    wa, wb = waypoints[a], waypoints[b]
    da = (wa[0] - pos[0]) * vx + (wa[1] - pos[1]) * vy
    db = (wb[0] - pos[0]) * vx + (wb[1] - pos[1]) * vy
    return a if da > db else b


def match_agents(agents, source_dynamic):
    """{agent id: index in source_dynamic}. By name first (pedsim ids are the
    scenario names, e.g. 'agent0'), then the rest greedily by distance to the
    source agent's waypoint path."""
    names = {d.get("name"): i for i, d in enumerate(source_dynamic)}
    out, used = {}, set()
    for a in agents:
        key = str(a["id"]).split("/")[-1]
        if key in names and names[key] not in used:
            out[a["id"]] = names[key]
            used.add(names[key])
    pairs = []
    for a in agents:
        if a["id"] in out:
            continue
        for j, d in enumerate(source_dynamic):
            if j in used:
                continue
            w = d.get("waypoints") or [d["pos"]]
            if len(w) == 1:
                dist = math.hypot(a["x"] - w[0][0], a["y"] - w[0][1])
            else:
                dist = min(_seg_dist(a["x"], a["y"], *w[k][:2], *w[(k + 1) % len(w)][:2]) for k in range(len(w)))
            pairs.append((dist, a["id"], j))
    for dist, aid, j in sorted(pairs):
        if aid in out or j in used or dist > 2.0:
            continue
        out[aid] = j
        used.add(j)
    return out


def agent_entry(a, source=None, lead_s=0.0, horizon=8.0):
    """Scenario entry for one pedestrian.

    a: {"id", "x", "y", "vx", "vy", optional "dest": (x, y)} in the map frame.
    source: the pedestrian's entry in the source scenario, if known; its
    remaining waypoints are kept, starting from the one it is heading for.
    Without one, it walks straight on along its velocity for `horizon` m."""
    x, y, vx, vy = a["x"], a["y"], a.get("vx", 0.0), a.get("vy", 0.0)
    sx, sy = x - vx * lead_s, y - vy * lead_s
    spawn = point(sx, sy)
    entry = {
        "name": str(a["id"]).split("/")[-1],
        "pos": spawn,
        "type": (source or {}).get("type", DEFAULT_TYPE),
        "model": (source or {}).get("model", DEFAULT_MODEL),
        "waypoint_mode": (source or {}).get("waypoint_mode", DEFAULT_WAYPOINT_MODE),
    }
    wps = (source or {}).get("waypoints") or []
    if len(wps) >= 2:
        k = next_waypoint_index((x, y), (vx, vy), wps, a.get("dest"))
        rest = wps[k:] + wps[:k]
        # pedsim's waypoint_mode 1 is RANDOM and starts with waypoints[0]: no spawn point first, or
        # about half the pedestrians turn back (T007 on jazz)
        entry["waypoints"] = [point(w[0], w[1]) for w in rest]
        entry["source_next_waypoint"] = k
    else:
        s = math.hypot(vx, vy)
        if s < STILL_SPEED:
            entry["waypoints"] = [spawn, point(x, y)]
        else:
            entry["waypoints"] = [spawn, point(x + vx / s * horizon, y + vy / s * horizon)]
    return entry


def build_scenario(robot, goal, agents, source=None, lead_s=0.0, robot_lead_s=0.0, horizon=8.0,
                   robot_vel=(0.0, 0.0)):
    """Scenario dict from a snapshot.

    robot: (x, y, yaw), goal: (x, y, yaw) or None (then the source's goal),
    agents: list of {"id", "x", "y", "vx", "vy", "dest"?} in the map frame,
    source: the scenario the snapshot was taken in (static obstacles and
    pedestrian waypoints are taken from it)."""
    src_dyn = ((source or {}).get("obstacles") or {}).get("dynamic") or []
    matched = match_agents(agents, src_dyn) if src_dyn else {}
    dynamic = [agent_entry(a, src_dyn[matched[a["id"]]] if a["id"] in matched else None, lead_s, horizon)
               for a in agents]
    if goal is None:
        goal = tuple(((source or {}).get("robots") or [{}])[0].get("goal", [robot[0], robot[1], 0.0]))
    rx = robot[0] - robot_vel[0] * robot_lead_s
    ry = robot[1] - robot_vel[1] * robot_lead_s
    obstacles = (source or {}).get("obstacles") or {}
    return {
        "robots": [{"start": [r3(rx), r3(ry), r3(robot[2])], "goal": [r3(goal[0]), r3(goal[1]), r3(goal[2] if len(goal) > 2 else 0.0)]}],
        "obstacles": {
            "static": obstacles.get("static", []),
            "dynamic": dynamic,
            "interactive": obstacles.get("interactive", []),
        },
    }


def strip_private(scenario):
    """A copy without our bookkeeping keys, for the task generator."""
    s = json.loads(json.dumps(scenario))
    for d in s["obstacles"]["dynamic"]:
        d.pop("source_next_waypoint", None)
    return s


def write_snapshot(out_dir, scenario, meta, stem=None):
    """Writes <stem>.json (scenario) and <stem>.meta.json; returns the scenario path."""
    os.makedirs(out_dir, exist_ok=True)
    if stem is None:
        stem = "snap_{}_{}".format(meta.get("source_scenario_name") or "unknown",
                                   time.strftime("%Y%m%d-%H%M%S"))
    path = os.path.join(out_dir, stem + ".json")
    k = 1
    while os.path.exists(path):
        path = os.path.join(out_dir, "{}_{}.json".format(stem, k))
        k += 1
    with open(path, "w") as f:
        json.dump(strip_private(scenario), f, indent=2)
    meta = dict(meta)
    meta["scenario_file"] = os.path.basename(path)
    meta["next_waypoint_from_source"] = {d["name"]: d.get("source_next_waypoint") for d in scenario["obstacles"]["dynamic"]}
    with open(path[:-5] + ".meta.json", "w") as f:
        json.dump(meta, f, indent=2)
    return path


def agents_from_relative(rel, place, speed=0.25):
    """Map-frame agents from robot-relative positions (e.g. read off a video).

    rel: list of {"dx", "dy", "heading" (rad, map frame) or None}; place: the
    map position (x, y) to put the robot at. The video gives no speed, so every
    walking pedestrian gets `speed` (pedsim VMAX)."""
    out = []
    for i, p in enumerate(rel):
        h = p.get("heading")
        vx, vy = (speed * math.cos(h), speed * math.sin(h)) if h is not None else (0.0, 0.0)
        out.append({"id": "agent{}".format(i), "x": place[0] + p["dx"], "y": place[1] + p["dy"], "vx": vx, "vy": vy})
    return out
