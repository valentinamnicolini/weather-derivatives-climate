# Does Climate Change Break Weather Derivative Pricing?

**Trend-aware stochastic temperature models vs. historical burn analysis**

Valentina Nicolini · University of Miami · Advisor: [Professor's name] · Work in progress (December 2026 – January 2027)

## Research question

Weather derivatives let energy companies, utilities and agricultural firms hedge temperature risk. The most common contracts, listed on the CME, pay out on cumulative Heating Degree Days (HDD) in winter or Cooling Degree Days (CDD) in summer:

- HDD = Σ max(65°F − Tᵢ, 0)
- CDD = Σ max(Tᵢ − 65°F, 0)

where Tᵢ = (Tmax + Tmin) / 2 is the daily average temperature.

Many practitioners price these contracts by **burn analysis**: the average payoff the contract would have had over the past 10–30 years. That assumes every past year comes from the same climate. If temperatures trend upward, older years overstate HDDs and understate CDDs, which biases prices.

This project measures that bias. It compares burn analysis with a mean-reverting stochastic temperature model that includes seasonality and a linear warming trend, priced by Monte Carlo simulation.

1. How large is the pricing error from untrended burn analysis, for HDD and CDD contracts?
2. Does the error differ across cities with different climates and warming rates?
3. How does the historical window (10, 20 or 30 years) trade off trend bias against small-sample noise?
4. How sensitive are prices to the assumed market price of risk?

**Hypothesis:** untrended burn analysis overprices winter HDD contracts and underprices summer CDD contracts, with larger errors for longer windows and faster-warming cities.

## Data

Daily maximum and minimum temperatures from NOAA's [Global Historical Climatology Network – Daily (GHCN-Daily)](https://www.ncei.noaa.gov/products/land-based-station/global-historical-climatology-network-daily), 1995–2025.

| City | Station | GHCN ID | Main contract |
|---|---|---|---|
| Chicago | O'Hare Airport | USW00094846 | Winter HDD |
| New York | LaGuardia Airport | USW00014732 | HDD and CDD |
| Atlanta | Hartsfield-Jackson Airport | USW00013874 | Summer CDD |
| Dallas | DFW Airport | USW00003927 | Summer CDD |

Cleaning: gaps of up to 3 days are filled by linear interpolation; longer gaps are left missing and reported in `tables/data_quality.csv`; February 29 is dropped; station changes are checked against NOAA's station history.

## Method

Daily temperature follows a mean-reverting Ornstein–Uhlenbeck process around a seasonal mean with a trend (Alaton, Djehiche and Stillberger, 2002):

```
dT(t) = [ s'(t) + κ ( s(t) − T(t) ) ] dt + σ(t) dW(t)
s(t)  = A + B·t + C·sin(2πt/365 + φ)
```

- **Estimation:** s(t) by least squares; κ from the AR(1) autocorrelation of deseasonalized residuals; σ(t) by month or a short Fourier series; residual diagnostics (Q-Q plots, Ljung–Box).
- **Pricing:** Monte Carlo simulation of temperature paths (Euler scheme), HDD/CDD call and put payoffs at $20 per degree day, discounted at the risk-free rate, with antithetic variates and a control variate. 95% confidence intervals for every price.
- **Benchmark:** burn analysis over 10-, 20- and 30-year windows, untrended and detrended.
- **Incomplete market:** prices across a range of market prices of risk λ, with λ = 0 as the baseline.
- **Out-of-sample check:** fit through 2020, compare with realized 2021–2025 indices.

## Repository layout

```
weatherderiv/          Python package
  config.py            stations, dates, base temperature, tick size
  data.py              download and clean NOAA data
  indices.py           HDD and CDD by season
  model.py             temperature model estimation and simulation (in progress)
  pricing.py           Monte Carlo pricing with variance reduction (in progress)
  burn.py              burn analysis benchmark (in progress)
scripts/
  reproduce_all.py     rebuilds every table and figure
notebooks/             exploration
data/raw/              downloaded station files (not committed)
data/processed/        cleaned daily data
tables/, figures/      outputs used in the paper
paper/                 the write-up
tests/                 unit tests
```

## Reproduce the results

Requires Python 3.10 or later.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python scripts/reproduce_all.py    # downloads the data and rebuilds tables/ and figures/
pytest                             # runs the tests
```

## Status

- [x] Repository, data download and cleaning, HDD/CDD indices
- [ ] Model estimation and diagnostics
- [ ] Monte Carlo pricing with variance reduction
- [ ] Burn analysis benchmark and comparison
- [ ] Sensitivity to window length and market price of risk
- [ ] Out-of-sample check
- [ ] Paper

## References

- Alaton, P., Djehiche, B. and Stillberger, D. (2002). On modelling and pricing weather derivatives. *Applied Mathematical Finance*, 9(1).
- Benth, F. E. and Šaltytė-Benth, J. (2007). The volatility of temperature and pricing of weather derivatives. *Quantitative Finance*, 7(5).
- Campbell, S. D. and Diebold, F. X. (2005). Weather forecasting for weather derivatives. *Journal of the American Statistical Association*, 100(469).
- Jewson, S. and Brix, A. (2005). *Weather Derivative Valuation*. Cambridge University Press.
- NOAA National Centers for Environmental Information. Global Historical Climatology Network – Daily (GHCN-Daily).
