# ============================================
# FILE: Src/contract_metadata.py
# ============================================

import re
import pandas as pd
from pandas.tseries.offsets import MonthEnd


# ============================================
# FUTURES MONTH MAP
# ============================================

MONTH_MAP = {

    "F": 1,
    "G": 2,
    "H": 3,
    "J": 4,
    "K": 5,
    "M": 6,
    "N": 7,
    "Q": 8,
    "U": 9,
    "V": 10,
    "X": 11,
    "Z": 12
}


# ============================================
# PARSE CONTRACT
# ============================================

def parse_contract(contract_name):

    """
    Example:
    CBF22 -> Jan 2022
    CBM24 -> Jun 2024
    """

    contract_name = (
        str(contract_name)
        .replace(".xlsx", "")
        .replace(".csv", "")
        .strip()
        .upper()
    )

    print(f"Parsing: {repr(contract_name)}")

    match = re.search(
        r'CB([FGHJKMNQUVXZ])(\d{2})',
        contract_name
    )

    if match is None:

        raise ValueError(
            f"Invalid contract name: {contract_name}"
        )

    month_code = match.group(1)

    year = int("20" + match.group(2))

    month = MONTH_MAP[month_code]

    return year, month


# ============================================
# GET ROLL DATE
# ============================================

def get_roll_date(year, month):

    """
    Roll 2 months before expiry.

    Example:
    Jun24 -> Roll on Apr30
    """

    contract_date = pd.Timestamp(
        year=year,
        month=month,
        day=1
    )

    # Roll month
    roll_month = (
        contract_date
        - pd.DateOffset(months=2)
    )

    # Last day of roll month
    roll_date = (
        roll_month
        + MonthEnd(0)
    )

    return roll_date


# ============================================
# SORT CONTRACTS
# ============================================

def sort_contracts(contract_list):

    return sorted(
        contract_list,
        key=lambda x: parse_contract(x)
    )