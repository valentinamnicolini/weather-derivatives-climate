"""Heating and cooling degree days, as defined on CME temperature contracts.

HDD = sum over days of max(base - T, 0), CDD = sum over days of max(T - base, 0),
with T the daily average temperature and base = 65F.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import config


def daily_hdd(tavg, base: float = config.BASE_TEMP_F):
    return np.maximum(base - np.asarray(tavg, dtype=float), 0.0)


def daily_cdd(tavg, base: float = config.BASE_TEMP_F):
    return np.maximum(np.asarray(tavg, dtype=float) - base, 0.0)


def _season_year(index: pd.DatetimeIndex, months: list[int]) -> pd.Index:
    """Label each day with its season. A Nov-Mar winter is labeled by the year it ends in."""
    years = index.year.to_numpy().copy()
    wraps = 12 in months and 1 in months
    if wraps:
        years = np.where(index.month >= 7, years + 1, years)
    return pd.Index(years, name="season")


def seasonal_index(tavg: pd.Series, kind: str = "HDD", base: float = config.BASE_TEMP_F,
                   complete_only: bool = True) -> pd.Series:
    """Total HDD (Nov-Mar) or CDD (May-Sep) for each season.

    Seasons with any missing day are dropped when complete_only is True,
    so a partial season never looks like a mild one.
    """
    kind = kind.upper()
    months = config.HDD_MONTHS if kind == "HDD" else config.CDD_MONTHS
    s = tavg[tavg.index.month.isin(months)]
    values = daily_hdd(s, base) if kind == "HDD" else daily_cdd(s, base)
    daily = pd.Series(values, index=s.index)
    daily[s.isna()] = np.nan
    seasons = _season_year(s.index, months)
    grouped = daily.groupby(seasons)
    totals = grouped.sum(min_count=1)
    if complete_only:
        year = pd.date_range("2001-01-01", "2001-12-31")  # a non-leap year
        expected = int(year.month.isin(months).sum())
        counts = grouped.count()
        totals = totals[counts == expected]
    totals.name = kind
    return totals
