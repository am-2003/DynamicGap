#!/usr/bin/env python3
"""Tests for il_keep's file handling (no ROS needed): python3 il_tools/test/test_il_keep.py"""
import importlib.machinery
import importlib.util
import os
import tempfile
import unittest

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "il_keep")
loader = importlib.machinery.SourceFileLoader("il_keep", PATH)
il_keep = importlib.util.module_from_spec(importlib.util.spec_from_loader("il_keep", loader))
loader.exec_module(il_keep)


class TestKeep(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)

    def path(self, name, text=None):
        p = os.path.join(self.dir.name, name)
        if text is not None:
            with open(p, "w") as f:
                f.write(text)
        return p

    def test_lock_with_and_without_timeout(self):
        self.assertEqual(il_keep.read_lock(self.path("a", "dgap_26-12-13_21-54-41 0 11 2 180.0")),
                         ("dgap_26-12-13_21-54-41", 11))
        self.assertEqual(il_keep.read_lock(self.path("b", "run 0 3 2")), ("run", 3))

    def test_stage_name(self):
        suite = self.path("s.yaml", "stages:\n- name: a_00\n- name: a_01\n")
        self.assertEqual(il_keep.stage_name(suite, 1), "a_01")

    def test_keep_once_in_order(self):
        p = self.path("sub/keep.txt")
        self.assertEqual(il_keep.add_to_keep(p, "b"), (True, 1))
        self.assertEqual(il_keep.add_to_keep(p, "a"), (True, 2))
        self.assertEqual(il_keep.add_to_keep(p, "b"), (False, 2))
        self.assertEqual(open(p).read(), "b\na\n")

    def test_hand_edited_list_without_final_newline(self):
        p = self.path("keep.txt", "a_1")
        self.assertEqual(il_keep.add_to_keep(p, "a"), (True, 2))
        self.assertEqual(open(p).read(), "a_1\na\n")


if __name__ == "__main__":
    unittest.main()
