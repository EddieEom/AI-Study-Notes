"""Offline checks using artificial answers only. Run with python -m unittest."""
import unittest

from curiosity import score, trials
from review import bucket, select


class PilotTests(unittest.TestCase):
    def test_design(self):
        rows = trials()
        self.assertEqual(rows, trials())
        self.assertEqual(len(rows), 576)
        for row in rows:
            row["answer"] = "조사"
        out = score(rows)
        self.assertEqual(len(out["conditions"]), 6)
        self.assertTrue(all(x["n"] == 96 for x in out["conditions"].values()))
        self.assertEqual(out["difference_pp"], {"word": 0, "neutral": 0})
        for row in rows:
            if row["arm"] != "definition" or row["horizon"] == 1:
                row["answer"] = row["block"][1][0]
        self.assertEqual(score(rows)["difference_pp"], {"word": 100, "neutral": 100})
        rows[0]["answer"] = "?"
        self.assertEqual(sum(x["invalid"] for x in score(rows)["conditions"].values()), 1)
        self.assertRaises(ValueError, score, rows[:-1])
        self.assertRaises(ValueError, score, rows[:-1] + rows[:1])
        rows[0]["answer"] = ""
        self.assertRaises(ValueError, score, rows)

    def test_select(self):
        p = [0.3] * 10 + [0.9] * 10
        self.assertEqual([bucket(i / 5) for i in range(6)], [0, 1, 2, 3, 4, 4])
        self.assertEqual(select(p, [])["overlap"], 10)
        self.assertEqual(select(p, [[0.9, 0]] * 9)["overlap"], 10)
        result = select(p, [[0.9, 0]] * 10)
        self.assertEqual(result["C"], list(range(10)))
        self.assertEqual(result["D"], list(range(10, 20)))
        self.assertEqual(result["overlap"], 0)
        self.assertRaises(ValueError, select, p[:-1], [])
        self.assertRaises(ValueError, select, [1.1] * 20, [])
