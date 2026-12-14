"""Project settings in one place, so every script uses the same choices."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"
FIGURES_DIR = ROOT / "figures"
TABLES_DIR = ROOT / "tables"

# GHCN-Daily airport stations. Confirm the choices with your advisor.
# Chicago and New York IDs checked against NOAA's station pages;
# check Atlanta and Dallas the same way before relying on them.
STATIONS = {
    "Chicago": "USW00094846",   # O'Hare International Airport
    "New York": "USW00014732",  # LaGuardia Airport
    "Atlanta": "USW00013874",   # Hartsfield-Jackson International Airport
    "Dallas": "USW00003927",    # Dallas/Fort Worth International Airport
}

START_DATE = "1995-01-01"
END_DATE = "2025-12-31"

BASE_TEMP_F = 65.0          # HDD/CDD base temperature, as on CME contracts
TICK_USD = 20.0             # dollars per degree day, as on CME contracts
MAX_GAP_TO_FILL = 3         # fill gaps of up to this many days by interpolation

HDD_MONTHS = [11, 12, 1, 2, 3]   # November-March winter season
CDD_MONTHS = [5, 6, 7, 8, 9]     # May-September summer season

# NOAA serves one CSV per station at this address.
GHCN_ACCESS_URL = (
    "https://www.ncei.noaa.gov/data/global-historical-climatology-network-daily/access/{station}.csv"
)
