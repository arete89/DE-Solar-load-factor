# German Solar Power Load Factor

Plots the 7-day rolling average of Germany's solar power load factor for the current year and the two prior years, overlaid on a common Jan–Dec axis for seasonal comparison.

![German solar load factor](german_solar_load_factor.png)

## What it shows

**Load factor** = solar generation (MW) ÷ installed solar capacity (MW), computed per 15-minute interval, averaged to a daily value, then smoothed with a centred 7-day rolling mean.

| Line | Meaning |
|---|---|
| Orange | Current year (year to date) |
| Blue | Previous year |
| Grey | Two years prior |

## Data source

[Fraunhofer ISE Energy Charts](https://energy-charts.info) public API (`api.energy-charts.info`). No API key required.

- `public_power`: 15-minute solar generation
- `installed_power`: monthly installed solar capacity (returned in GW, converted to MW)

## Requirements

```bash
pip install requests pandas matplotlib
```

Python 3.9+ recommended.

## Usage

```bash
python german_solar_load_factor.py
```

Fetches live data and saves `german_solar_load_factor.png` in the working directory. The current year's end date tracks today's date.

## Limitations

- **Capacity is a monthly step function.** Installed capacity is updated once a month, so the denominator jumps at month boundaries instead of growing smoothly. The most recent months are provisional and may be revised.
- **Possible numerator/denominator mismatch.** Generation comes from "public" net generation data, which may not capture all self-consumed or behind-the-meter rooftop output. Installed capacity covers the whole fleet, and may be quoted as DC peak capacity while generation is AC. Either effect would bias load factor downward. Treat levels as indicative, not as an official statistic. Year-over-year comparisons are more reliable than absolute values.
- **Curtailment is not separated out.** Output reduced by grid curtailment or negative-price shutdowns counts as lower load factor.
- **Night-time zeros are included.** The daily mean averages all 15-minute intervals, so values are low (roughly 10–20% annually) and strongly seasonal. This is not a daytime capacity factor.
- **Rolling-window edges.** The 7-day window is centred with a minimum of 4 observations, so the first and last few days of each series use fewer points and are noisier.
- **Day alignment across years.** Years are overlaid by day position on a dummy Jan–Dec axis. In leap years (e.g. 2024) dates after 29 Feb sit one day off relative to other years.
- **API dependence.** The Energy Charts responses carry a `deprecated` flag, so endpoints, units or response formats may change. The script assumes capacity in GW and `"MM.YYYY"` time strings, and will need updating if either changes. Public API availability and rate limits are outside this project's control.
- **Historical data can be revised.** Re-running later may give slightly different numbers for past periods.

## License

MIT
