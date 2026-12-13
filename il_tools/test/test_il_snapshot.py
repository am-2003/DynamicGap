#!/usr/bin/env python3
"""il_snapshot_lib (scenario from a snapshot) and il_crowd_moments (crowd measures,
events, disc detection on a drawn frame). No ROS needed."""

import importlib.machinery
import importlib.util
import math
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import il_snapshot_lib as lib  # noqa: E402


def load(name):
    loader = importlib.machinery.SourceFileLoader(name, os.path.join(HERE, "..", name))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


SOURCE = {
    "robots": [{"start": [15.0, 12.0, 0.0], "goal": [28.0, 5.0, 0.0]}],
    "obstacles": {
        "static": [{"name": "shelf0", "model": "long_shelf", "pos": [10.0, 10.0, 0.0]}],
        "dynamic": [
            {"name": "agent0", "pos": [0.0, 0.0, 0.0], "type": "adult", "model": "person_single_circle",
             "waypoints": [[0.0, 0.0, 0.0], [10.0, 0.0, 0.0]], "waypoint_mode": 1},
            {"name": "agent1", "pos": [0.0, 5.0, 0.0], "type": "adult", "model": "person_single_circle",
             "waypoints": [[0.0, 5.0, 0.0], [0.0, 15.0, 0.0], [5.0, 15.0, 0.0]], "waypoint_mode": 1},
        ],
        "interactive": [],
    },
}


class TestSnapshotLib(unittest.TestCase):
    def test_next_waypoint_follows_velocity(self):
        wps = SOURCE["obstacles"]["dynamic"][0]["waypoints"]
        self.assertEqual(lib.next_waypoint_index((4.0, 0.1), (0.25, 0.0), wps), 1)
        self.assertEqual(lib.next_waypoint_index((4.0, 0.1), (-0.25, 0.0), wps), 0)

    def test_destination_wins(self):
        wps = SOURCE["obstacles"]["dynamic"][0]["waypoints"]
        self.assertEqual(lib.next_waypoint_index((4.0, 0.1), (0.25, 0.0), wps, dest=(0.1, 0.0)), 0)

    def test_match_by_name_then_geometry(self):
        agents = [{"id": "agent1", "x": 0.0, "y": 9.0, "vx": 0, "vy": 0.2},
                  {"id": "pedX", "x": 6.0, "y": 0.2, "vx": 0.2, "vy": 0}]
        m = lib.match_agents(agents, SOURCE["obstacles"]["dynamic"])
        self.assertEqual(m, {"agent1": 1, "pedX": 0})

    def test_build_keeps_static_and_remaining_loop(self):
        agents = [{"id": "agent1", "x": 2.0, "y": 15.0, "vx": 0.25, "vy": 0.0}]
        s = lib.build_scenario((3.0, 4.0, 0.5), None, agents, SOURCE, lead_s=2.0)
        self.assertEqual(s["robots"][0]["start"], [3.0, 4.0, 0.5])
        self.assertEqual(s["robots"][0]["goal"], [28.0, 5.0, 0.0])  # from the source
        self.assertEqual(s["obstacles"]["static"], SOURCE["obstacles"]["static"])
        d = s["obstacles"]["dynamic"][0]
        self.assertEqual(d["pos"], [1.5, 15.0, 0.0])  # 2 s back along its velocity
        self.assertEqual(d["waypoints"][0], d["pos"])
        self.assertEqual(d["waypoints"][1:], [[5.0, 15.0, 0.0], [0.0, 5.0, 0.0], [0.0, 15.0, 0.0]])

    def test_unknown_pedestrian_walks_straight_on(self):
        agents = [{"id": "x", "x": 1.0, "y": 1.0, "vx": 0.0, "vy": 0.5}]
        d = lib.build_scenario((0, 0, 0), (5, 5, 0), agents, None, horizon=4.0)["obstacles"]["dynamic"][0]
        self.assertEqual(d["waypoints"], [[1.0, 1.0, 0.0], [1.0, 5.0, 0.0]])

    def test_write_strips_bookkeeping(self):
        import json
        import tempfile
        agents = [{"id": "agent0", "x": 4.0, "y": 0.0, "vx": 0.25, "vy": 0.0}]
        s = lib.build_scenario((0, 0, 0), (1, 1, 0), agents, SOURCE)
        with tempfile.TemporaryDirectory() as d:
            p = lib.write_snapshot(d, s, {"source_scenario_name": "src"})
            p2 = lib.write_snapshot(d, s, {"source_scenario_name": "src"})
            self.assertNotEqual(p, p2)
            with open(p) as f:
                out = json.load(f)
            self.assertNotIn("source_next_waypoint", out["obstacles"]["dynamic"][0])
            with open(p[:-5] + ".meta.json") as f:
                self.assertEqual(json.load(f)["next_waypoint_from_source"], {"agent0": 1})

    def test_agents_from_relative(self):
        a = lib.agents_from_relative([{"dx": 1.0, "dy": 0.0, "heading": math.pi / 2},
                                      {"dx": 0.0, "dy": -2.0, "heading": None}], (10.0, 20.0), speed=0.2)
        self.assertAlmostEqual(a[0]["x"], 11.0)
        self.assertAlmostEqual(a[0]["vy"], 0.2)
        self.assertEqual((a[1]["vx"], a[1]["vy"]), (0.0, 0.0))


class Args:
    in_r, in_sectors, in_n = 2.5, 5, 5
    near_r, near_n = 3.0, 4
    group_n, group_link, group_r = 4, 1.5, 2.0
    merge_s, min_s, max_event_s, fps = 1.0, 1.0, 8.0, 2.0


class TestCrowdMoments(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            import cv2  # noqa: F401
            import numpy  # noqa: F401
        except ImportError:
            raise unittest.SkipTest("needs opencv and numpy")
        cls.cm = load("il_crowd_moments")

    def test_surrounded_is_in_crowd(self):
        rel = [(2.0 * math.cos(a), 2.0 * math.sin(a)) for a in [k * math.pi / 3 for k in range(6)]]
        self.assertEqual(self.cm.frame_measures(rel, Args)["label"], "in_crowd")

    def test_group_on_one_side_is_near(self):
        rel = [(2.0, 0.0), (2.5, 0.5), (3.5, 0.3), (4.5, 0.0)]
        m = self.cm.frame_measures(rel, Args)
        self.assertEqual(m["label"], "near_crowd")
        self.assertEqual(m["sectors"], 1)

    def test_sparse_is_nothing(self):
        self.assertEqual(self.cm.frame_measures([(5.0, 0.0), (0.0, -6.0)], Args)["label"], "")

    def test_events_merge_and_split(self):
        rows = []
        for i in range(60):  # 30 s near a crowd, then 2 s surrounded
            t = i / 2.0
            rows.append({"t": t, "label": "near_crowd", "score": i % 7, "n_1m5": 0, "n_2m5": 1, "n_3m": 4,
                         "sectors": 2, "closest_m": 1.0})
        for i in range(4):
            rows.append({"t": 30.0 + i / 2.0, "label": "in_crowd", "score": 20, "n_1m5": 2, "n_2m5": 6,
                         "n_3m": 7, "sectors": 6, "closest_m": 0.5})
        ev = self.cm.events_from(rows, Args)
        near = [e for e in ev if e["label"] == "near_crowd"]
        self.assertGreaterEqual(len(near), 3)  # split into pieces of <= 8 s
        self.assertTrue(all(e["end_s"] - e["start_s"] <= Args.max_event_s for e in near))
        inc = [e for e in ev if e["label"] == "in_crowd"]
        self.assertEqual(len(inc), 1)
        self.assertEqual((inc[0]["start_s"], inc[0]["end_s"]), (30.0, 31.5))

    def test_detects_drawn_discs(self):
        import cv2
        import numpy as np
        img = np.full((600, 800, 3), 255, np.uint8)
        cv2.circle(img, (400, 300), 19, (0, 0, 0), -1)  # robot
        peds = [(500, 300), (400, 180), (250, 420)]
        for x, y in peds:
            cv2.circle(img, (x - 25, y), 18, (200, 200, 200), -1)  # trail
            cv2.circle(img, (x, y), 18, (128, 128, 128), -1)
        roi = (0, 0, 800, 600)
        found = self.cm.detect_peds(img, roi, 18.7)
        self.assertEqual(len(found), 3)
        rob = self.cm.detect_robot(img, roi, (390, 290), 19)
        self.assertLess(math.hypot(rob[0] - 400, rob[1] - 300), 2)
        h = self.cm.trail_heading(img, roi, (500.0, 300.0), 18.7, [])
        self.assertLess(abs(h), 0.2)  # trail on the left: walking right (+x)



class TestCrowdMomentsSessions(unittest.TestCase):
    """Sessions mode on a fake session (no ROS): a crowd closes in on the robot in a training
    episode; the same moment in an eval-scenario episode is skipped."""

    def test_session_events(self):
        from types import SimpleNamespace as NS
        try:
            cm = load("il_crowd_moments")
        except SystemExit:
            self.skipTest("needs numpy")

        def stamp(t):
            return NS(to_sec=lambda: t)

        def q(yaw=0.0):
            return NS(x=0.0, y=0.0, z=math.sin(yaw / 2), w=math.cos(yaw / 2))

        def odom(x, y):
            return NS(header=NS(frame_id="rto/odom"),
                      pose=NS(pose=NS(position=NS(x=x, y=y), orientation=q())))

        def peds(t, rob):
            agents = []
            for k in range(6):  # six pedestrians on a ring that shrinks: 4 m at t=0 -> 1.5 m at t=5
                a = 2 * math.pi * k / 6
                r = max(1.5, 4.0 - 0.5 * t)
                x, y = rob[0] + r * math.cos(a), rob[1] + r * math.sin(a)
                agents.append(NS(header=NS(frame_id="odom"), pose=NS(position=NS(x=x, y=y)),
                                 twist=NS(linear=NS(x=-0.5 * math.cos(a), y=-0.5 * math.sin(a)))))
            return NS(header=NS(frame_id="odom"), agent_states=agents)

        tf = NS(transforms=[NS(header=NS(frame_id="map"), child_frame_id="odom",
                               transform=NS(translation=NS(x=0.0, y=0.0), rotation=q())),
                            NS(header=NS(frame_id="map"), child_frame_id="rto/odom",
                               transform=NS(translation=NS(x=0.0, y=0.0), rotation=q()))])

        def messages(session_dir, topics=None):
            yield "/tf_static", tf, stamp(0.0)
            for base, rob in ((10.0, (5.0, 5.0)), (100.0, (20.0, 5.0))):
                for i in range(0, 80):
                    t = base + i * 0.1
                    yield "/rto/odom", odom(*rob), stamp(t)
                    yield "/pedsim_simulator/pedsim_agents_data", peds(t - base, rob), stamp(t)

        fake = NS(load_episode_events=lambda d: [
            {"event": "reset", "episode": "0", "sim_time": "10.0", "scenario_file": "train_crowd.json"},
            {"event": "reset", "episode": "1", "sim_time": "100.0", "scenario_file": "il_eval_v3.json"}],
            sample_topic=lambda d: "/rto/manual_gap_sample", SAMPLE_TOPIC_SUFFIX="/manual_gap_sample",
            read_messages=messages)
        sys.modules["il_bags"] = fake
        try:
            args = Args()
            args.fps, args.skip_s, args.approach_speed, args.closing_n = 2.0, 1.5, 0.1, 3
            args.exclude_scenario = "eval|heldout"
            args.contact_dist = 0.5
            rows = cm.scan_session("fake", args)
        finally:
            del sys.modules["il_bags"]
        self.assertTrue(rows)
        self.assertEqual({r["episode"] for r in rows}, {0})  # the eval episode is skipped
        ev = cm.events_from(rows, Args)
        inc = [e for e in ev if e["label"] == "in_crowd"]
        self.assertEqual(len(inc), 1)
        self.assertGreaterEqual(inc[0]["peak_at_s"], 3.0)  # ring within 2.5 m from t = 3 s
        self.assertEqual(inc[0]["scenario_file"], "train_crowd.json")
        self.assertEqual(inc[0]["max_approaching_3m"], 6)


class TestContactEvents(unittest.TestCase):
    def test_contact_event_and_snapshot_time(self):
        cm = load("il_crowd_moments")
        rows = []
        for i in range(40):  # 20 s at 2 Hz: a pedestrian closes in, touches at 12-13 s
            t = 100 + i / 2.0
            d = max(0.3, 5.0 - 0.4 * (i / 2.0))
            label = "contact" if d <= 0.5 else ""
            rows.append({"t": t, "at_s": i / 2.0, "episode": 0, "scenario_file": "x.json", "label": label,
                         "score": 0, "n_1m5": 0, "n_2m5": 0, "n_3m": 1, "sectors": 1, "closest_m": d,
                         "approaching_3m": 1})
        ev = cm.events_from(rows, Args)
        c = [e for e in ev if e["label"] == "contact"]
        self.assertEqual(len(c), 1)
        self.assertAlmostEqual(c[0]["start_at_s"], 11.5)
        self.assertEqual(c[0]["min_closest_m"], 0.3)


if __name__ == "__main__":
    unittest.main()
