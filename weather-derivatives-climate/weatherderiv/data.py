"""Download and clean NOAA GHCN-Daily temperature data.

GHCN-Daily reports TMAX and TMIN in tenths of a degree Celsius.
We convert to Fahrenheit and form the daily average (Tmax + Tmin) / 2,
which is how CME temperature contracts settle.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import requests

from . import config


def download_station(station_id: str, dest_dir: Path = config.RAW_DIR, overwrite: bool = False) -> Path:
    """Download one station's full GHCN-Daily CSV to data/raw/ and return its path."""
    dest_dir.mkdir(parents=True, exist_ok=True)
    path = dest_dir / f"{station_id}.csv"
    if path.exists() and not overwrite:
        return path
    url = config.GHCN_ACCESS_URL.format(station=station_id)
    resp = requests.get(url, timeout=120)
    resp.raise_for_status()
    path.write_bytes(resp.content)
    return path


def tenths_c_to_f(x: pd.Series) -> pd.Series:
    """Convert tenths of a degree Celsius to degrees Fahrenheit."""
    return x / 10.0 * 9.0 / 5.0 + 32.0


def load_raw(path: Path) -> pd.DataFrame:
    """Read a GHCN-Daily station CSV and keep the date, TMAX and TMIN."""
    df = pd.read_csv(path, usecols=lambda c: c in {"DATE", "TMAX", "TMIN"}, parse_dates=["DATE"])
    df = df.rename(columns={"DATE": "date", "TMAX": "tmax", "TMIN": "tmin"}).set_index("date").sort_index()
    df["tmax"] = tenths_c_to_f(df["tmax"])
    df["tmin"] = tenths_c_to_f(df["tmin"])
    return df


def _fill_short_gaps(s: pd.Series, max_gap: int) -> pd.Series:
    """Interpolate only runs of missing days no longer than max_gap; leave longer runs missing."""
    isna = s.isna()
    run_id = (isna != isna.shift()).cumsum()
    run_len = isna.groupby(run_id).transform("sum")
    filled = s.interpolate(method="linear", limit_area="inside")
    return s.where(~(isna & (run_len <= max_gap)), filled)


def clean(df: pd.DataFrame, start: str = config.START_DATE, end: str = config.END_DATE,
          max_gap: int = config.MAX_GAP_TO_FILL) -> pd.DataFrame:
    """Return a clean daily series with columns tmax, tmin, tavg and filled.

    Steps, as in the proposal:
    1. Reindex to every calendar day between start and end, so gaps show as NaN.
    2. Fill gaps of up to `max_gap` days by linear interpolation; mark them in `filled`.
       Longer gaps stay NaN so you can see and report them.
    3. Drop February 29, so every year has 365 days.
    Station changes are not in this file: check NOAA's station history (HOMR) and note them.
    """
    days = pd.date_range(start, end, freq="D")
    out = df.reindex(days)[["tmax", "tmin"]]
    missing = out.isna().any(axis=1)
    for col in ["tmax", "tmin"]:
        out[col] = _fill_short_gaps(out[col], max_gap)
    out["filled"] = missing & out[["tmax", "tmin"]].notna().all(axis=1)
    out["tavg"] = (out["tmax"] + out["tmin"]) / 2.0
    out = out[~((out.index.month == 2) & (out.index.day == 29))]
    out.index.name = "date"
    return out


def gap_report(clean_df: pd.DataFrame) -> dict:
    """Summarize data quality: filled days and days still missing."""
    return {
        "days": int(len(clean_df)),
        "filled_days": int(clean_df["filled"].sum()),
        "still_missing": int(clean_df["tavg"].isna().sum()),
    }


def build_dataset(stations: dict = config.STATIONS) -> pd.DataFrame:
    """Download, clean and save every station; return one long table and save a gap report."""
    frames, reports = [], []
    config.PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    for city, sid in stations.items():
        cleaned = clean(load_raw(download_station(sid)))
        cleaned.to_csv(config.PROCESSED_DIR / f"{sid}_clean.csv")
        frames.append(cleaned.assign(city=city, station=sid))
        reports.append({"city": city, "station": sid, **gap_report(cleaned)})
    config.TABLES_DIR.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(reports).to_csv(config.TABLES_DIR / "data_quality.csv", index=False)
    return pd.concat(frames)
