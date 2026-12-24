#!/usr/bin/env python3
"""il_score_labels: one label per scored candidate (needs manual_gap_msgs, no ROS master)."""

import importlib.machinery
import importlib.util
import math
import os
import unittest

from manual_gap_msgs.msg import ManualGapCandidate, ManualGapSample
from visualization_msgs.msg import Marker

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "il_score_labels")
loader = importlib.machinery.SourceFileLoader("il_score_labels", PATH)
labels = importlib.util.module_from_spec(importlib.util.spec_from_loader("il_score_labels", loader))
loader.exec_module(labels)


def sample(scores, selected, ends=None, costs=None):
    s = ManualGapSample(selected_idx=selected)
    s.header.frame_id = "rto/odom"
    for i, score in enumerate(scores):
        c = ManualGapCandidate(model_score=score, dg_cost=costs[i] if costs else 1.0)
        c.terminal_pose.position.x, c.terminal_pose.position.y = ends[i] if ends else (3.0 * i, 0.0)
        s.candidates.append(c)
    return s


def texts(array):
    return {m.id: m for m in array.markers if m.type == Marker.TEXT_VIEW_FACING and m.action == Marker.ADD}


class ScoreLabelsTest(unittest.TestCase):

    def test_every_scored_candidate_in_one_message(self):
        out = labels.markers(sample([2.0, 1.0, float("nan"), -3.0], selected=0))
        self.assertEqual(Marker.DELETEALL, out.markers[0].action)
        self.assertEqual({0: "* 73% (2.0)", 1: "27% (1.0)", 3: "0% (-3.0)"}, {i: m.text for i, m in texts(out).items()})

    def test_infinite_dynamic_gap_cost_is_flagged(self):
        out = texts(labels.markers(sample([1.0, 1.0], 1, costs=[2.0, float("inf")])))
        self.assertEqual(("50% (1.0)", "* 50% (1.0) !"), (out[0].text, out[1].text))

    def test_no_scores_only_clears(self):
        for s in (sample([], -1), sample([float("nan")], -1)):
            self.assertEqual([Marker.DELETEALL], [m.action for m in labels.markers(s).markers])

    def test_large_scores_do_not_overflow(self):
        probs = labels.softmax([5000.0, 4999.0, -5000.0])
        self.assertAlmostEqual(1.0, sum(probs))
        self.assertAlmostEqual(math.exp(1.0), probs[0] / probs[1])

    def test_labels_of_trajectories_ending_together_do_not_overlap(self):
        out = [m for m in texts(labels.markers(sample([1.0] * 14, 0, ends=[(1.0, 1.0)] * 14))).values()]
        boxes = [(m.pose.position.x, m.pose.position.y, labels.CHAR_WIDTH * m.scale.z * len(m.text), m.scale.z) for m in out]
        for i, (x, y, w, h) in enumerate(boxes):
            for x2, y2, w2, h2 in boxes[:i]:
                self.assertTrue(abs(x - x2) >= (w + w2) / 2 - 1e-9 or abs(y - y2) >= (h + h2) / 2 - 1e-9)

    def test_label_is_past_the_end_of_its_trajectory(self):
        out = texts(labels.markers(sample([1.0, 1.0], 0, ends=[(3.0, 0.0), (0.0, -3.0)])))
        width = labels.CHAR_WIDTH * out[0].scale.z * len(out[0].text)
        self.assertGreater(out[0].pose.position.x - width / 2, 3.0)
        self.assertLess(out[1].pose.position.y + out[1].scale.z / 2, -3.0)

    def test_paths_only_when_asked(self):
        s = sample([1.0, 0.0], 0)
        self.assertFalse([m for m in labels.markers(s).markers if m.type == Marker.LINE_STRIP and m.ns == "path"])
        self.assertEqual(2, len([m for m in labels.markers(s, paths=True).markers if m.ns == "path"]))


if __name__ == "__main__":
    unittest.main()
