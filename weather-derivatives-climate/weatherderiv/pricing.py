"""Monte Carlo pricing of HDD/CDD options (proposal week 3).

Payoff of a call on the index I with strike K: tick * max(I - K, 0),
tick = $20 per degree day. Discount at the risk-free rate and average across paths.
Variance reduction: antithetic variates, and the index itself as a control variate
(its expected value under the model has a closed form).
"""


def price_option(index_paths, strike, kind="call", tick=20.0, rate=0.0, maturity_years=0.5):
    """Return the price and a 95% confidence interval."""
    raise NotImplementedError


def price_with_control_variate(index_paths, strike, expected_index, kind="call", tick=20.0, rate=0.0,
                               maturity_years=0.5):
    """Same as price_option, using the index as a control variate; report the standard-error reduction."""
    raise NotImplementedError
