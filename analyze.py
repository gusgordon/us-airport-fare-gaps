"""Make the airport comparison files from the pinned DOT extract. Python 3.10+."""

import csv
from collections import defaultdict
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
from statistics import median

DATA = Path(__file__).resolve().parent / "docs"
SHA256 = "b6bac8c7118888601c167db067e8345898434d5321a6876df344bc9a675c873a"


def load():
    source = DATA / "markets.csv"
    if sha256(source.read_bytes()).hexdigest() != SHA256:
        raise ValueError(
            "Expected the Q1 2026 DOT extract. Check markets.csv against the README."
        )
    with source.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def compare(rows, cutoff):
    """Hold either airport fixed, vary airports in the opposite DOT city market."""
    groups = defaultdict(list)
    for row in rows:
        passengers = Decimal(row["passengers"])
        if passengers < cutoff:
            continue
        for fixed, other in (("1", "2"), ("2", "1")):
            key = (
                row["airport_" + fixed],
                row["citymarketid_" + other],
                row["city" + other],
            )
            groups[key].append(
                (row["airport_" + other], Decimal(row["fare"]), passengers)
            )
    return {
        key: sorted(routes, key=lambda route: (route[1], route[0]))
        for key, routes in sorted(groups.items())
        if len(routes) > 1
    }


def gap(routes):
    return routes[-1][1] - routes[0][1]


def export(groups, rows):
    cities = {r["airport_" + i]: r["city" + i] for r in rows for i in "12"}
    panels = []
    with (DATA / "comparisons.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(
            [
                "fixed_airport",
                "other_city_market_id",
                "other_market",
                "airports_by_mean_fare",
                "lowest_mean_usd",
                "highest_mean_usd",
                "gap_usd",
            ]
        )
        for (fixed, market, name), routes in groups.items():
            spread = f"{gap(routes):.2f}"
            writer.writerow(
                [
                    fixed,
                    market,
                    name,
                    " ".join(r[0] for r in routes),
                    f"{routes[0][1]:.2f}",
                    f"{routes[-1][1]:.2f}",
                    spread,
                ]
            )
            panels.append(
                dict(
                    fixed=fixed,
                    home=cities[fixed],
                    market=market,
                    city=name,
                    gap=spread,
                    options=[
                        dict(code=code, fare=f"{price:.2f}", daily=f"{daily:.1f}")
                        for code, price, daily in routes
                    ],
                )
            )
    (DATA / "comparisons.json").write_text(
        json.dumps(panels, ensure_ascii=False, separators=(",", ":")) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    data = load()
    print("Daily minimum | Comparisons | Median gap | Gap >= $50 | Gap >= $100")
    for minimum in (10, 25, 50, 100, 200):
        results = compare(data, minimum)
        gaps = [gap(routes) for routes in results.values()]
        print(
            f"{minimum:13} | {len(results):11} | {median(gaps):10.2f} | "
            f"{sum(g >= 50 for g in gaps):10} | {sum(g >= 100 for g in gaps):11}"
        )
        if minimum == 50:
            export(results, data)
