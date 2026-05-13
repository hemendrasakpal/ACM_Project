# ============================================
# FILE: src/config.py
# ============================================

from pathlib import Path

# ============================================
# BASE DIRECTORY
# ============================================

BASE_DIR = Path(__file__).resolve().parent.parent

# ============================================
# RAW DATA
# ============================================

RAW_DATA_DIR = (
    BASE_DIR
    / "Data"
    / "Raw Data"
)

SC_DIR = (
    RAW_DATA_DIR
    / "INE Crude - China time"
)

BZ_DIR = (
    RAW_DATA_DIR
    / "BZ GMT"
)

FX_PATH = (
    RAW_DATA_DIR
    / "USDCNH GMT.csv"
)

# ============================================
# OUTPUT DIRECTORIES
# ============================================

OUTPUT_DIR = (
    BASE_DIR
    / "Data"
    / "Output"
)

SPREADS_DIR = (
    OUTPUT_DIR
    / "Spreads"
)

CONTINUOUS_DIR = (
    OUTPUT_DIR
    / "Continuous"
)

BACKTEST_DIR = (
    OUTPUT_DIR
    / "Backtests"
)

STATISTICS_DIR = (
    OUTPUT_DIR
    / "Statistics"
)

# ============================================
# VALIDATION
# ============================================

VALIDATION_DIR = (

    BASE_DIR

    / "Data"

    / "Validation"

)

# ============================================
# CREATE DIRECTORIES
# ============================================

for directory in [

    OUTPUT_DIR,

    SPREADS_DIR,

    CONTINUOUS_DIR,

    BACKTEST_DIR,

    STATISTICS_DIR,

    VALIDATION_DIR

]:

    directory.mkdir(

        parents=True,

        exist_ok=True

    )