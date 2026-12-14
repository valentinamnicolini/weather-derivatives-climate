"""Rebuild every table and figure from scratch.

Run from the repository root:  python scripts/reproduce_all.py
Add each new stage here as you write it, so this one script stays the full pipeline.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from weatherderiv import config, data, indices


def stage_data():
    print("1. Downloading and cleaning NOAA data...")
    df = data.build_dataset()
    print(pd.read_csv(config.TABLES_DIR / "data_quality.csv").to_string(index=False))
    return df


def stage_indices(df):
    print("2. Historical HDD and CDD by season...")
    rows = []
    fig, axes = plt.subplots(2, 1, figsize=(8, 7), sharex=True)
    for city, g in df.groupby("city"):
        t = g["tavg"]
        hdd, cdd = indices.seasonal_index(t, "HDD"), indices.seasonal_index(t, "CDD")
        rows.append({"city": city, "HDD mean": hdd.mean(), "HDD sd": hdd.std(),
                     "CDD mean": cdd.mean(), "CDD sd": cdd.std()})
        axes[0].plot(hdd.index, hdd.values, marker="o", ms=3, label=city)
        axes[1].plot(cdd.index, cdd.values, marker="o", ms=3, label=city)
    axes[0].set_ylabel("Winter HDD (Nov-Mar)")
    axes[1].set_ylabel("Summer CDD (May-Sep)")
    axes[1].set_xlabel("Season")
    axes[0].legend(frameon=False, ncol=4)
    fig.tight_layout()
    config.FIGURES_DIR.mkdir(exist_ok=True)
    fig.savefig(config.FIGURES_DIR / "seasonal_indices.png", dpi=150)
    summary = pd.DataFrame(rows).round(1)
    summary.to_csv(config.TABLES_DIR / "index_summary.csv", index=False)
    print(summary.to_string(index=False))


if __name__ == "__main__":
    df = stage_data()
    stage_indices(df)
    # Next stages (add as you build them): model estimation, Monte Carlo pricing,
    # burn analysis, sensitivity to window length and lambda, out-of-sample check.
    print("Done. Tables in tables/, figures in figures/.")
