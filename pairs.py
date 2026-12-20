"""Compare one airport change with a full grid of qualifying pairs."""

import csv
import json
from collections import defaultdict
from decimal import ROUND_HALF_UP, Decimal
from itertools import product

from analyze import DATA
from changes import PERIODS, extracts

OUT = DATA / "pairs"


def cents(amount):
    return str(amount.quantize(Decimal(".01"), rounding=ROUND_HALF_UP))


def compare_starts(routes):
    """Compare every start with the best other pair sharing either airport."""
    if len({price for price, _ in routes.values()}) != len(routes):
        raise ValueError("Tied fares in the same grid. Review before ranking.")
    price = {key: fare for key, (fare, _) in routes.items()}
    best = min(price, key=price.get)
    for key in sorted(routes):
        a, b = key
        other = min(
            (k for k in price if k != key and (k[0] == a or k[1] == b)),
            key=price.get,
        )
        yield dict(
            start="-".join(key),
            mean_usd=cents(price[key]),
            daily_passengers=str(routes[key][1]),
            best_one_change="-".join(other),
            one_change_usd=cents(price[other]),
            best_any_pair="-".join(best),
            minimum_usd=cents(price[best]),
            gap_usd=cents(price[key] - price[best]),
            missed_usd=cents(min(price[key], price[other]) - price[best]),
            lower_only_with_two=int(price[best] < price[key] < price[other]),
        )


def grids(files, cutoff):
    codes = defaultdict(set)
    for rows in files:
        for row in rows:
            for i in "12":
                codes[row["citymarketid_" + i]].add(row["airport_" + i])
    for period, rows in zip(PERIODS, files, strict=True):
        markets = defaultdict(dict)
        for row in rows:
            passengers = Decimal(row["passengers"])
            if passengers < cutoff:
                continue
            group = (
                row["citymarketid_1"],
                row["citymarketid_2"],
                row["city1"],
                row["city2"],
            )
            pair = row["airport_1"], row["airport_2"]
            if pair in markets[group]:
                raise ValueError(f"Duplicate pair {pair} in {period}.")
            markets[group][pair] = Decimal(row["fare"]), passengers
        for (c, d, city1, city2), routes in sorted(markets.items()):
            a, b = map(set, zip(*routes))
            if min(len(a), len(b)) < 2:
                continue
            missing = sorted(set(product(a, b)) - routes.keys())
            yield dict(
                quarter=period,
                market_1=c,
                market_2=d,
                city_1=city1,
                city_2=city2,
                codes_1=sorted(a),
                codes_2=sorted(b),
                outside_1=sorted(codes[c] - a),
                outside_2=sorted(codes[d] - b),
                observed=len(routes),
                possible=len(a) * len(b),
                missing=["-".join(k) for k in missing],
                starts=[] if missing else list(compare_starts(routes)),
            )


def csv_file(name, rows):
    with (OUT / name).open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def export(candidates):
    complete = [g for g in candidates if g["starts"]]
    (OUT / "grids.json").write_text(
        json.dumps(complete, ensure_ascii=False, separators=(",", ":")) + "\n",
        encoding="utf-8",
    )
    csv_file(
        "starts.csv",
        [
            {k: g[k] for k in ("quarter", "market_1", "market_2", "city_1", "city_2")}
            | item
            for g in complete
            for item in g["starts"]
        ],
    )
    csv_file(
        "coverage.csv",
        [
            {
                k: " ".join(v) if isinstance(v, list) else v
                for k, v in g.items()
                if k != "starts"
            }
            for g in candidates
        ],
    )


if __name__ == "__main__":
    files = extracts()
    print("Minimum | Candidates | Complete | Starts | Only both | Gap >= $10*")
    for minimum in (10, 25, 50, 100, 200):
        candidates = list(grids(files, minimum))
        complete = [g for g in candidates if g["starts"]]
        starts = [s for g in complete for s in g["starts"]]
        cases = [s for s in starts if s["lower_only_with_two"]]
        print(
            f"{minimum:7} | {len(candidates):10} | {len(complete):8} | {len(starts):6} | "
            f"{len(cases):9} | {sum(Decimal(s['gap_usd']) >= 10 for s in cases)}"
        )
        if minimum == 50:
            export(candidates)
    print("* Among starts where only changing both helped, using displayed gaps")
