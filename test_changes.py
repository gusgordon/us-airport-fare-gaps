import unittest
from decimal import Decimal

from changes import extracts, match, panel, transitions


class AirportChanges(unittest.TestCase):
    def test_later_winner_is_not_always_the_runner_up(self):
        key = ("LAS", "32457", "Bay Area")
        fares = [
            {"SFO": Decimal("80"), "SJC": Decimal("81.9"), "OAK": Decimal("90.001")},
            {"SJC": Decimal("92"), "OAK": Decimal("85"), "SFO": Decimal("99")},
        ]
        (row,) = transitions([(key, fares)])
        self.assertEqual(row["previous_lead_usd"], Decimal("1.9"))
        self.assertEqual(row["next_winners_prior_gap_usd"], Decimal("10.001"))
        self.assertEqual(row["previous_winners_new_gap_usd"], Decimal("14"))
        oak = panel(key, fares)["airports"][0]
        self.assertEqual(oak["code"], "OAK")
        self.assertEqual(oak["within"], [11, 0])

    def test_fixed_airport_set_and_results(self):
        files = extracts()
        groups = list(match(files, 50))
        self.assertEqual(len(groups), 441)
        self.assertEqual(sum(len(p[0]) for _, p in groups), 1092)
        self.assertTrue(
            all(p[0].keys() == p[1].keys() == p[2].keys() for _, p in groups)
        )
        rows = list(transitions(groups))
        self.assertEqual(len(rows), 882)
        flips = [r for r in rows if r["changed"]]
        self.assertEqual(len(flips), 98)
        self.assertEqual(
            len({(r["fixed_airport"], r["other_city_market_id"]) for r in flips}), 85
        )
        self.assertEqual(sum(r["next_winners_prior_gap_usd"] <= 25 for r in rows), 870)
        self.assertEqual(len(list(match(files, 100))), 308)
