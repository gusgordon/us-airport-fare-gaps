"""Match airport choices over three quarters and compare consecutive rankings."""

import csv
import json
from collections import Counter
from hashlib import sha256
from math import ceil

from analyze import DATA, compare, load

OUT = DATA / "changes"
PREVIOUS = {
    "2025-Q3": "be46eb89be0d71451a751fa64993ca00a7d33a3fddc314c911091158eaa1bb67",
    "2025-Q4": "9bd898d20f5c93e9e15f607c4ac7737255545522f64dbe7206df324078bb4790",
}
PERIODS = (*PREVIOUS, "2026-Q1")


def extracts():
    files = []
    for period, digest in PREVIOUS.items():
        source = OUT / (period.lower() + ".csv")
        if sha256(source.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Check the DOT extract for {period}.")
        with source.open(encoding="utf-8", newline="") as f:
            files.append(list(csv.DictReader(f)))
    return [*files, load()]


def match(files, cutoff):
    """Use the identical set of qualifying airports in every quarter."""
    groups = [compare(rows, cutoff) for rows in files]
    for key in sorted(set.intersection(*(set(q) for q in groups))):
        fares = [{code: fare for code, fare, _ in q[key]} for q in groups]
        if not all(q.keys() == fares[0].keys() for q in fares):
            continue
        if any(q[key][0][1] == q[key][1][1] for q in groups):
            raise ValueError(f"Tied minimum in {key}. Report separately.")
        yield key, fares


def transitions(matched):
    for (fixed, market, city), quarters in matched:
        for i, (q, next_q) in enumerate(zip(quarters, quarters[1:])):
            first, second = sorted(q, key=q.get)[:2]
            new = min(next_q, key=next_q.get)
            yield dict(
                fixed_airport=fixed,
                other_city_market_id=market,
                other_market=city,
                airports=" ".join(sorted(q)),
                from_quarter=PERIODS[i],
                to_quarter=PERIODS[i + 1],
                previous_lowest=first,
                next_lowest=new,
                changed=int(first != new),
                previous_lead_usd=q[second] - q[first],
                next_winners_prior_gap_usd=q[new] - q[first],
                previous_winners_new_gap_usd=next_q[first] - next_q[new],
            )


def panel(key, quarters):
    fixed, market, city = key
    lows = [min(q.values()) for q in quarters]
    return dict(
        fixed=fixed,
        market=market,
        city=city,
        airports=[
            dict(
                code=code,
                fares=[f"{q[code]:.2f}" for q in quarters],
                # Smallest whole-dollar setting that includes this airport.
                within=[ceil(q[code] - low) for q, low in zip(quarters, lows)],
            )
            for code in sorted(quarters[0])
        ],
    )


def main():
    files = extracts()
    matched = list(match(files, 50))
    rows = list(transitions(matched))
    with (OUT / "transitions.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow(
                {k: f"{v:.8f}" if k.endswith("_usd") else v for k, v in row.items()}
            )
    cities = {r["airport_" + i]: r["city" + i] for r in files[-1] for i in "12"}
    panels = [
        dict(panel(key, quarters), home=cities[key[0]]) for key, quarters in matched
    ]
    (OUT / "panels.json").write_text(
        json.dumps(panels, separators=(",", ":"), ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(len(matched), "groups,", len(rows), "transitions")
    print(
        "Changes per group",
        Counter(
            sum(row["changed"] for row in rows[i : i + 2])
            for i in range(0, len(rows), 2)
        ),
    )
    for floor, limit in [(0, 10), (10, 25), (25, 50), (50, float("inf"))]:
        band = [r for r in rows if floor <= r["previous_lead_usd"] < limit]
        print(
            f"Prior lead [{floor}, {limit})",
            sum(r["changed"] for r in band),
            "of",
            len(band),
        )
    for dollars in [0, 10, 25, 50]:
        count = sum(
            value <= dollars
            for p in panels
            for a in p["airports"]
            for value in a["within"][:2]
        )
        held = sum(r["next_winners_prior_gap_usd"] <= dollars for r in rows)
        print(f"Within ${dollars}", count, "options,", held, "included next lowest")


if __name__ == "__main__":
    main()
