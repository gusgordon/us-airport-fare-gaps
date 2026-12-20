import unittest
from collections import Counter
from decimal import Decimal
from statistics import median

from analyze import compare, gap, load


class AirportStudy(unittest.TestCase):
    def test_threshold_and_direction(self):
        def row(a, b, left, right, daily, fare):
            return dict(
                airport_1=a,
                airport_2=b,
                citymarketid_1=left,
                citymarketid_2=right,
                city1=left,
                city2=right,
                passengers=daily,
                fare=fare,
            )

        rows = [
            row("DCA", "BOS", "DC", "Boston", "50", "170.377"),
            row("BOS", "BWI", "Boston", "DC", "70", "218.864"),
            row("BOS", "IAD", "Boston", "DC", "49.99", "121.00"),
            row("BOS", "LGA", "Boston", "NY", "110", "130.00"),
        ]
        groups = compare(rows, 50)
        self.assertEqual(list(groups), [("BOS", "DC", "DC")])
        options = groups["BOS", "DC", "DC"]
        self.assertEqual([code for code, *_ in options], ["DCA", "BWI"])
        self.assertEqual(gap(options), Decimal("48.487"))

    def test_study_and_dc_examples(self):
        rows = load()
        pairs = {tuple(sorted((r["airport_1"], r["airport_2"]))) for r in rows}
        self.assertEqual(len(pairs), len(rows))
        groups = compare(rows, 50)
        self.assertEqual(len(groups), 561)
        self.assertEqual(round(median(map(gap, groups.values())), 2), Decimal("43.26"))
        dc = {
            fixed: routes[0][0]
            for (fixed, market, _), routes in groups.items()
            if market == "30852" and {r[0] for r in routes} == {"DCA", "BWI", "IAD"}
        }
        self.assertEqual((dc["BOS"], dc["SEA"]), ("DCA", "BWI"))
        self.assertEqual(Counter(dc.values()), {"DCA": 20, "BWI": 20, "IAD": 9})
