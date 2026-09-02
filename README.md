# DE-Solar-load-factor
A Python script that plots the 7-day rolling average of Germany's solar power
load factor for the current year and the two prior years, overlaid on a common
Jan–Dec axis for seasonal comparison.

## What it shows

**Load factor** = total solar generation (MW) ÷ total installed solar capacity (MW). 
A higher load factor means the fleet is running closer to its nameplate capacity.

## Data source

[Fraunhofer ISE Energy Charts](https://energy-charts.info) public API
(`api.energy-charts.info`). No API key required.

## Requirements

Python 3.9+ recommended.
pip install requests pandas matplotlib

## Usage

Fetches live data and saves the chart as `german_solar_load_factor.png` in the
working directory. Re-run any time to refresh — the current year's end date
automatically tracks today.

## License

MIT
