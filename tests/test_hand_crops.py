# -*- coding: utf-8 -*-
"""Colour cards marked by eye (data/hand_crops.json): over chart_side.py's, with the photograph's shape."""
import os, sys, unittest
from unittest import mock
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data"))
import picture_cuts as P

FILES = {"chart_sides.json": {"m:a": ["l", 0.1], "m:b": ["t", 0.2], "m:c": 0},
         "hand_crops.json": {"m:a": ["r", 0.15, 1.5], "m:b": [0, 0, 0.8], "m:d": ["t", 0.05, 1.6]}}

class HandCrops(unittest.TestCase):
    def setUp(self):
        p = mock.patch.object(P, "_load", lambda f: dict(FILES.get(f, {}))); p.start(); self.addCleanup(p.stop)

    def test_a_mark_by_eye_wins_and_no_card_means_no_cut(self):
        self.assertEqual(P.charts(), {"m:a": ["r", 0.15], "m:d": ["t", 0.05]})

    def test_the_work_gets_the_photographs_shape_once(self):
        ws = [{"im": "m:d"}, {"im": "m:b", "ir": 0.8}, {"im": None}, {}]
        self.assertEqual(P.late(ws), 1)
        self.assertEqual(ws[0]["ir"], 1.6)
        self.assertEqual(P.late(ws), 0)

    def test_only_a_cut_or_a_look_clears_a_carded_museums_photograph(self):
        mus = ["Eesti Kunstimuuseum", "Tartu Kunstimuuseum", "Pärnu Muuseum", "Hiiumaa Muuseumid"]
        ws = [{"im": im, "mu": 1} for im in ("m:a", "m:b", "m:c", "m:d", "m:e", "g:x", None)] + [{"im": "m:e", "mu": 0}, {"im": "m:e"}, {"im": "m:f", "mu": 2}, {"im": "m:g", "mu": 3}, {"im": "m:d", "mu": 3}]
        self.assertEqual(P.unchecked(ws, mus), {2, 4, 9, 10})   # c: chart_side.py saw no card, nobody has looked; e: never read

if __name__ == "__main__": unittest.main()
