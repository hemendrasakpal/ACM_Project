# ============================================
# FILE: Src/config.py
# ============================================

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# ============================================
# RAW DATA PATHS
# ============================================

RAW_DATA_DIR = BASE_DIR / "Data" / "Raw Data"

SC_DIR = RAW_DATA_DIR / "INE Crude - China time"
BZ_DIR = RAW_DATA_DIR / "BZ GMT"
FX_PATH = RAW_DATA_DIR / "USDCNH GMT.csv"

# ============================================
# PROCESSED DATA PATHS
# ============================================

PROCESSED_DIR = BASE_DIR / "Data" / "Processed"

MERGED_CONTRACTS_DIR = PROCESSED_DIR / "Merged_Contracts"
SPREADS_DIR = PROCESSED_DIR / "Spreads"
STATISTICS_DIR = PROCESSED_DIR / "Statistics"

CONTINUOUS_DIR = BASE_DIR / "Data" / "Continuous"

# ============================================
# OUTPUTS
# ============================================

OUTPUTS_DIR = BASE_DIR / "Outputs"

CHARTS_DIR = OUTPUTS_DIR / "Charts"
BACKTEST_DIR = OUTPUTS_DIR / "Backtests"
REPORTS_DIR = OUTPUTS_DIR / "Reports"

# ============================================
# CREATE DIRECTORIES
# ============================================

ALL_DIRS = [
    MERGED_CONTRACTS_DIR,
    SPREADS_DIR,
    STATISTICS_DIR,
    CONTINUOUS_DIR,
    CHARTS_DIR,
    BACKTEST_DIR,
    REPORTS_DIR
]

for directory in ALL_DIRS:
    
    # Create parent dir if not present and skip error if already present 
    directory.mkdir(parents=True, exist_ok=True)

# ============================================
# STRATEGY PARAMETERS
# ============================================

ZSCORE_WINDOW = 100
ZSCORE_ENTRY = 2
ZSCORE_EXIT = 0.5

BOLLINGER_WINDOW = 20
BOLLINGER_STD = 2

TRANSACTION_COST = 0.0005
RISK_FREE_RATE = 0