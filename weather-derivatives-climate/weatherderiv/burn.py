"""Burn analysis benchmark (proposal week 3).

Price a contract as the average payoff it would have had over the last
10, 20 or 30 seasons, both as observed (untrended) and after detrending
past seasons to today's climate.
"""


def burn_price(seasonal_index, strike, window_years, kind="call", tick=20.0, detrend=False):
    """Average historical payoff over the last `window_years` seasons."""
    raise NotImplementedError
