import unittest
from decimal import Decimal

from changes import extracts
from pairs import compare_starts, grids


class AirportPairs(unittest.TestCase):
    def test_comparison_before_rounding(self):
        prices = {"AC": "20.004", "AD": "20.008", "BC": "21", "BD": "19.996"}
        routes = {tuple(k): (Decimal(v), Decimal(60)) for k, v in prices.items()}
        start, next_pair, _, lowest = compare_starts(routes)
        self.assertEqual(start["mean_usd"], start["minimum_usd"])
        self.assertEqual(start["gap_usd"], "0.01")
        self.assertEqual(start["lower_only_with_two"], 1)
        self.assertEqual(next_pair["lower_only_with_two"], 0)
        self.assertEqual(lowest["missed_usd"], "0.00")

    def test_incomplete_markets_and_full_comparisons(self):
        candidates = list(grids(extracts(), 50))
        self.assertEqual(len(candidates), 112)
        complete = [g for g in candidates if g["starts"]]
        self.assertEqual(len(complete), 27)
        for grid in candidates:
            self.assertEqual(grid["observed"] + len(grid["missing"]), grid["possible"])
            self.assertEqual(bool(grid["missing"]), not grid["starts"])
        starts = [s for g in complete for s in g["starts"]]
        self.assertEqual(len(starts), 138)
        self.assertEqual(sum(s["lower_only_with_two"] for s in starts), 13)
        self.assertEqual(
            [s["missed_usd"] for s in starts if s["start"] == "ORD-DAL"],
            ["39.81", "42.64", "39.16"],
        )
