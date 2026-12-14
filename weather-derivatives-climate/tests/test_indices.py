import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from weatherderiv import data, indices  # noqa: E402


def test_daily_degree_days():
    t = np.array([50.0, 65.0, 80.0])
    assert indices.daily_hdd(t).tolist() == [15.0, 0.0, 0.0]
    assert indices.daily_cdd(t).tolist() == [0.0, 0.0, 15.0]


def test_winter_season_spans_new_year():
    days = pd.date_range("2000-11-01", "2001-03-31")
    days = days[~((days.month == 2) & (days.day == 29))]
    t = pd.Series(55.0, index=days)  # 10 HDD every day
    hdd = indices.seasonal_index(t, "HDD")
    assert list(hdd.index) == [2001]
    assert hdd.loc[2001] == 10.0 * len(days)


def test_incomplete_season_dropped():
    days = pd.date_range("2001-05-01", "2001-09-30")
    t = pd.Series(75.0, index=days)
    t.iloc[10] = np.nan
    assert indices.seasonal_index(t, "CDD").empty


def test_unit_conversion():
    assert data.tenths_c_to_f(pd.Series([0.0, 100.0])).tolist() == [32.0, 50.0]


def test_clean_fills_short_gaps_and_drops_feb29():
    idx = pd.date_range("2000-02-25", "2000-03-05")
    raw = pd.DataFrame({"tmax": 60.0, "tmin": 40.0}, index=idx)
    raw = raw.drop(pd.Timestamp("2000-03-02"))
    out = data.clean(raw, start="2000-02-25", end="2000-03-05")
    assert pd.Timestamp("2000-02-29") not in out.index
    assert out.loc["2000-03-02", "filled"]
    assert out["tavg"].eq(50.0).all()


def test_long_gaps_left_missing():
    idx = pd.date_range("2001-01-01", "2001-01-20")
    raw = pd.DataFrame({"tmax": 60.0, "tmin": 40.0}, index=idx).drop(idx[5:10])  # 5-day gap
    out = data.clean(raw, start="2001-01-01", end="2001-01-20", max_gap=3)
    assert out["tavg"].isna().sum() == 5
    assert not out["filled"].any()
