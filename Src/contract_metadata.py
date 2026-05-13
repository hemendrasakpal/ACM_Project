# ============================================
# FILE: src/contract_metadata.py
# ============================================

import re
import pandas as pd
from pandas.tseries.offsets import BDay


# ============================================
# MONTH CODE MAP
# ============================================

MONTH_MAP = {

    "F": 1,   # Jan
    "G": 2,   # Feb
    "H": 3,   # Mar
    "J": 4,   # Apr
    "K": 5,   # May
    "M": 6,   # Jun
    "N": 7,   # Jul
    "Q": 8,   # Aug
    "U": 9,   # Sep
    "V": 10,  # Oct
    "X": 11,  # Nov
    "Z": 12   # Dec
}


# ============================================
# PARSE CONTRACT
# ============================================

def parse_contract(contract_name):

    """
    Example:
    CBM24 -> June 2024
    CBN24 -> July 2024
    """

    match = re.search(
        r'CB([FGHJKMNQUVXZ])(\d{2})',
        contract_name
    )

    if match is None:

        raise ValueError(
            f"Invalid contract name: {contract_name}"
        )

    month_code = match.group(1)

    year = int(
        "20" + match.group(2)
    )

    month = MONTH_MAP[month_code]

    return year, month


# ============================================
# SORT CONTRACTS
# ============================================

def sort_contracts(contract_list):

    return sorted(
        contract_list,
        key=lambda x: parse_contract(x)
    )


# ============================================
# CALENDAR ROLL DATE
# ============================================

def get_calendar_roll_date(
    year,
    month,
    roll_offset_months=2
):

    """
    Calendar Roll Logic

    Example:
    Jun24 contract
    rolls at end of Apr24

    Parameters
    ----------
    year : int
    month : int
    roll_offset_months : int

    Returns
    -------
    pd.Timestamp
    """

    contract_month = pd.Timestamp(

        year=year,
        month=month,
        day=1

    )

    # ========================================
    # ROLL MONTH
    # ========================================

    roll_month = (

        contract_month

        - pd.DateOffset(
            months=roll_offset_months
        )

    )

    # ========================================
    # LAST BUSINESS DAY
    # ========================================

    roll_date = (

        (
            roll_month
            + pd.offsets.MonthEnd(0)
        )

        - BDay(0)

    )

    return pd.Timestamp(
        roll_date
    )


# ============================================
# EXPIRY ROLL DATE
# ============================================

def get_expiry_roll_date(
    contract_name,
    business_days_before_expiry=5
):

    """
    Expiry Roll Logic

    Approximation:
    expiry = last business day
    of contract month

    roll = N business days before expiry

    Parameters
    ----------
    contract_name : str
    business_days_before_expiry : int

    Returns
    -------
    pd.Timestamp
    """

    year, month = parse_contract(
        contract_name
    )

    # ========================================
    # CONTRACT MONTH
    # ========================================

    contract_month = pd.Timestamp(

        year=year,
        month=month,
        day=1

    )

    # ========================================
    # LAST BUSINESS DAY OF MONTH
    # ========================================

    expiry_date = (

        (
            contract_month
            + pd.offsets.MonthEnd(0)
        )

        - BDay(0)

    )

    # ========================================
    # ROLL BEFORE EXPIRY
    # ========================================

    roll_date = (

        expiry_date

        - BDay(
            business_days_before_expiry
        )

    )

    return pd.Timestamp(
        roll_date
    )