#!/usr/bin/env python3
"""
German solar power load factor – 7-day rolling average line chart.

Data source: Fraunhofer ISE Energy Charts public API
             https://api.energy-charts.info

Load factor = (solar generation, MW)
            / (solar installed capacity, MW)

Three overlaid lines on a Jan–Dec x-axis:
  • Current year (YTD)
  • Previous year
  • Two years prior

Requirements:
    pip install requests pandas matplotlib
"""

from __future__ import annotations

from datetime import date

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd
import requests

BASE_URL = "https://api.energy-charts.info"
TODAY = date.today()
CURRENT_YEAR = TODAY.year
YEARS = [CURRENT_YEAR - 2, CURRENT_YEAR - 1, CURRENT_YEAR]


def _get(endpoint: str, **params) -> dict:
    r = requests.get(f"{BASE_URL}/{endpoint}", params=params, timeout=120)
    r.raise_for_status()
    return r.json()


def fetch_generation(year: int) -> pd.Series:
    """Return 15-min total solar generation (MW) for *year*, UTC-indexed."""
    end = TODAY.isoformat() if year == CURRENT_YEAR else f"{year}-12-31"
    data = _get(
        "public_power",
        country="de",
        start=f"{year}-01-01T00:00Z",
        end=f"{end}T23:59Z",
    )

    times = pd.to_datetime(data["unix_seconds"], unit="s", utc=True)
    pts = {pt["name"]: pt["data"] for pt in data["production_types"]}

    zeros = [0] * len(times)
    solar  = pd.Series(pts.get("Solar")  or zeros, index=times, dtype=float).fillna(0)
    return solar


def fetch_capacity() -> pd.Series:
    """
    Return monthly total installed solar capacity (MW), UTC-indexed.
    The API returns times as "MM.YYYY" strings (e.g. "01.2026").
    """
    data = _get("installed_power", country="de", time_step="monthly")

    raw_times = data.get("time") or data.get("unix_seconds")
    if raw_times is None:
        raise RuntimeError(f"Unexpected keys in installed_power: {list(data.keys())}")

    if isinstance(raw_times[0], str):
        # Format: "MM.YYYY" → parse as the first day of each month
        times = pd.to_datetime(raw_times, format="%m.%Y", utc=True)
    else:
        times = pd.to_datetime(raw_times, unit="s", utc=True)

    pts = {pt["name"]: pt["data"] for pt in data.get("production_types", [])}

    def _series(keyword: str) -> pd.Series:
        vals = next((v for k, v in pts.items() if keyword.lower() in k.lower()), None)
        return pd.Series(vals if vals else 0, index=times, dtype=float).ffill()

    # API returns capacity in GW; convert to MW to match generation units
    return _series("solar") * 1000


def rolling_load_factor(gen: pd.Series, cap: pd.Series) -> pd.Series:
    """
    Align monthly capacity onto the generation timestamps (forward-fill),
    compute load factor = gen / cap, daily-average, then 7-day rolling mean.
    """
    # Expand capacity to cover all generation timestamps via forward-fill
    combined_idx = gen.index.union(cap.index)
    cap_aligned = cap.reindex(combined_idx, method="ffill").reindex(gen.index)

    lf = gen.div(cap_aligned).replace([float("inf"), -float("inf")], float("nan"))
    daily = lf.resample("D").mean()
    return daily.rolling(7, center=True, min_periods=4).mean()



def plot(series: dict[int, pd.Series]) -> None:
    STYLE: dict[int, tuple[str, float]] = {
        CURRENT_YEAR - 2: ("#94a3b8", 1.4),  # muted slate
        CURRENT_YEAR - 1: ("#3b82f6", 1.7),  # steel blue
        CURRENT_YEAR:     ("#f97316", 2.2),  # orange – current year stands out
    }

    fig, ax = plt.subplots(figsize=(13, 6))

    for year in sorted(series):
        s = series[year]
        color, lw = STYLE[year]
        label = f"{CURRENT_YEAR} (YTD)" if year == CURRENT_YEAR else str(year)

        # Align all years onto a common Jan–Dec dummy axis (2000) for overlay
        dummy_idx = pd.date_range("2000-01-01", periods=len(s), freq="D")
        ax.plot(dummy_idx, s.values * 100, color=color, linewidth=lw, label=label)

    ax.xaxis.set_major_locator(mdates.MonthLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
    ax.set_xlim(pd.Timestamp("2000-01-01"), pd.Timestamp("2000-12-31"))
    ax.set_ylim(bottom=0)

    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda y, _: f"{y:.0f}%"))
    ax.set_ylabel("Load factor (%)", fontsize=11)
    ax.set_title(
        "German Solar Power Load Factor — 7-Day Rolling Average\n"
        "Solar  |  Source: Fraunhofer ISE Energy Charts",
        fontsize=12,
        fontweight="bold",
        pad=12,
    )
    ax.legend(fontsize=11, framealpha=0.9)
    ax.grid(axis="y", alpha=0.3, linestyle="--")
    ax.grid(axis="x", alpha=0.15)
    ax.spines[["top", "right"]].set_visible(False)

    plt.tight_layout()
    out_path = "german_solar_load_factor.png"
    plt.savefig(out_path, dpi=150, bbox_inches="tight")
    print(f"\nChart saved → {out_path}")
    plt.show()



def main() -> None:
    print("German Solar Power Load Factor")
    print("=" * 40)

    print("\nFetching installed solar capacity …")
    cap = fetch_capacity()
    print(f"  Coverage : {cap.index.min().date()} – {cap.index.max().date()}")
    print(f"  Latest   : {cap.iloc[-1]:,.0f} MW total installed solar")

    results: dict[int, pd.Series] = {}
    for year in YEARS:
        print(f"\nFetching {year} generation …")
        gen = fetch_generation(year)
        print(f"  Records  : {len(gen):,}  |  {gen.index.min().date()} – {gen.index.max().date()}")
        lf = rolling_load_factor(gen, cap)
        results[year] = lf
        print(f"  Mean LF  : {lf.mean():.1%}  |  max: {lf.max():.1%}  |  min: {lf.min():.1%}")

    print("\nRendering chart …")
    plot(results)


if __name__ == "__main__":
    main()
