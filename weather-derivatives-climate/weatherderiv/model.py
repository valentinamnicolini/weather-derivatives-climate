"""Mean-reverting temperature model (Alaton, Djehiche and Stillberger, 2002).

dT = [s'(t) + kappa (s(t) - T)] dt + sigma(t) dW
s(t) = A + B t + C sin(2 pi t / 365 + phi)

Week 1-2 of the proposal. Each function below says what it should do;
fill them in as you work through the estimation.
"""


def fit_seasonal_mean(tavg):
    """Fit A, B, C, phi by least squares. Tip: C sin(wt + phi) = a sin(wt) + b cos(wt), which is linear."""
    raise NotImplementedError


def estimate_kappa(residuals):
    """Estimate mean-reversion speed from the AR(1) coefficient of the deseasonalized residuals."""
    raise NotImplementedError


def estimate_sigma(residuals, kappa):
    """Estimate sigma(t) month by month, and as a short Fourier series."""
    raise NotImplementedError


def simulate_paths(params, start, n_days, n_paths, antithetic=True, seed=0):
    """Simulate temperature paths with an Euler scheme."""
    raise NotImplementedError
