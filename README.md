# U.S. airport fare gaps · Q1 2026

**How much did average fares differ across airports serving the same area?** Using U.S. Department of Transportation data, we found a median gap of **$43.26 each way** across 561 comparisons. Each comparison keeps one airport fixed and varies the airport at the other end.

[Explore the 13 metro areas](https://gusgordon.github.io/us-airport-fare-gaps/) · [Download the results](docs/comparisons.csv) · [Read the SQL notebook](https://nbviewer.org/github/gusgordon/us-airport-fare-gaps/blob/main/airports.ipynb) · [Run in Colab](https://colab.research.google.com/github/gusgordon/us-airport-fare-gaps/blob/main/airports.ipynb)

## An example with the Washington airports

| Other end | BWI | DCA | IAD | Highest minus lowest |
| --- | ---: | ---: | ---: | ---: |
| [Boston, BOS](https://gusgordon.github.io/us-airport-fare-gaps/#compare-30852-BOS) | $218.86 | **$170.38** | $190.12 | $48.48 |
| [Seattle, SEA](https://gusgordon.github.io/us-airport-fare-gaps/#compare-30852-SEA) | **$294.04** | $352.83 | $316.46 | $58.79 |

Among the 49 comparisons that included all three airports, BWI and DCA each had the lowest average in 20. IAD had the lowest average in nine.

DOT reports the amount people paid each way, combining both travel directions and different cabin classes. Schedule, connections and passenger mix can all affect the result. A historical gap can suggest airports to check. It cannot tell a traveler what they would save today.

## Changes between quarters

[Compare three quarters of airport fares](https://gusgordon.github.io/us-airport-fare-gaps/changes/) · [Download 882 transitions](docs/changes/transitions.csv) · [Try a $5 watchlist](https://gusgordon.github.io/us-airport-fare-gaps/changes/#watch-32457-LAS-5)

Did the same airport keep the lowest average? From July 2025 through March 2026, 441 groups had the same set of qualifying airports in all three quarters. Of those, **85 changed leaders at least once**. The other 356 kept the same leader. Each group supplies two observations. Out of 882, the airport with the lowest average changed 98 times.

The study uses the Q1 extract below plus the same fields for [Q3 2025](https://data.transportation.gov/resource/tfrh-tu9e.csv?$select=year,quarter,citymarketid_1,citymarketid_2,city1,city2,airport_1,airport_2,passengers,fare&year=2025&quarter=3&$order=citymarketid_1,citymarketid_2,airport_1,airport_2&$limit=15000) and [Q4 2025](https://data.transportation.gov/resource/tfrh-tu9e.csv?$select=year,quarter,citymarketid_1,citymarketid_2,city1,city2,airport_1,airport_2,passengers,fare&year=2025&quarter=4&$order=citymarketid_1,citymarketid_2,airport_1,airport_2&$limit=15000). We downloaded all three on December 20, 2026. The periods start with the [July 2025 survey change](https://www.bts.gov/topics/airlines-and-airports/origin-and-destination-survey-data). The identical set rule uses hindsight and favors busier routes. These results describe the sample.

* In [transitions.csv](docs/changes/transitions.csv), `previous_lead_usd` measures the prior gap between the two lowest averages. `next_winners_prior_gap_usd` measures how far the new leader had been above the earlier minimum. `previous_winners_new_gap_usd` measures how far the former leader is above the new minimum. A group can have more than two airports, so the first two figures can differ even when the leader changes.
* In [panels.json](docs/changes/panels.json), each airport has three `fares` in chronological order, rounded to cents. Each `within` value is the smallest whole-dollar watchlist limit that includes the airport. A zero marks the lowest average. We compute the thresholds on unrounded values.

## Reproduce it locally

Run the following commands from the repository root with Python 3.10 or newer. The analysis uses the standard library and requires no network or keys.

```sh
python3 analyze.py
python3 changes.py
python3 -m unittest
python3 -m http.server 8000 --bind 127.0.0.1 --directory docs
```

Open [the local study](http://127.0.0.1:8000/) to explore the routes. The [notebook](airports.ipynb) runs the calculation independently using SQLite. Outside a checkout it downloads one public CSV and checks the file digest before use.

* [markets.csv](docs/markets.csv) contains 2,080 distinct airport pairs from DOT Table 1a. The 50-passenger cutoff leaves 1,479 pairs.
* [comparisons.csv](docs/comparisons.csv) contains one row per fixed airport and opposite DOT market with two or more qualifying airports. Alternative airports are ordered by mean fare. Each gap uses unrounded values and can differ by a cent from the difference between displayed prices.
* [comparisons.json](docs/comparisons.json) includes every qualifying airport in each comparison, the daily passenger average and the mean fare in USD.

A route can contribute to comparisons at both ends. The 561 groups represent 462 distinct city-market pairs. The median gives each group equal weight. Raising the daily minimum from 50 to 100 leaves 390 comparisons with a median gap of $41.26. The table covers a subset of U.S. routes and the result depends on the cutoff.

## Check current prices

Ignav created this analysis using the public DOT source. The [Ignav Playground](https://ignav.com/playground) lets you compare current quotes separately. The explorer’s search buttons prepare one request per route. They never run searches automatically.

1. Pick individual [airport codes](https://ignav.com/docs/airports) and use the same [point of sale](https://ignav.com/docs/markets), cabin and baggage assumptions.
2. Request a [calendar of departure dates](https://ignav.com/docs/cheapest-dates) for each airport. Keep missing prices empty.
3. Use an [exact search](https://ignav.com/docs/search) for a date that works. Account for travel time and ground transfers. The [Python analysis guide](https://ignav.com/docs/solutions/fare-analytics) shows how to record new observations over time.

## Source and reuse

U.S. Department of Transportation, Office of Aviation Analysis. [Domestic Airfare Consumer Report, Table 1a](https://data.transportation.gov/Aviation/Consumer-Airfare-Report-Table-1a-All-U-S-Airport-P/tfrh-tu9e), January–March 2026. We retrieved this [ten-column extract](https://data.transportation.gov/resource/tfrh-tu9e.csv?$select=year,quarter,citymarketid_1,citymarketid_2,city1,city2,airport_1,airport_2,passengers,fare&year=2026&quarter=1&$order=citymarketid_1,citymarketid_2,airport_1,airport_2&$limit=15000) on December 20, 2026. [DOT’s methodology](https://www.transportation.gov/policy/aviation-policy/air-fare-information-consumers) explains how it treats taxes, fees, rewards and extras. We apply the passenger filter directly because the file includes rows with fewer than ten passengers per day.

The federal source data is public domain in the United States as indicated in [DOT’s metadata](https://data.transportation.gov/api/views/tfrh-tu9e.json). The code and original comparison files are available under the [MIT license](LICENSE). DOT did not produce this analysis.

To cite the study, use Ignav (2026). *U.S. airport fare gaps by city market, Q1 2026.* [Version 1.0.0](https://github.com/gusgordon/us-airport-fare-gaps/tree/v1.0.0).

For the three-quarter results, use Ignav (2026). *[Changes in U.S. airport fare rankings, Q3 2025 to Q1 2026](https://gusgordon.github.io/us-airport-fare-gaps/changes/).* Version 1.1.0.
