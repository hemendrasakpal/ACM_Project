# ============================================
# FILE: Src/continuous_builder.py
# ============================================

import pandas as pd

from Src.contract_metadata import (
    parse_contract,
    get_roll_date,
    sort_contracts
)


# ============================================
# BUILD CONTINUOUS SERIES
# ============================================

def build_continuous_series(
    contract_spreads
):

    print("Building continuous series...")

    # ========================================
    # SORT CONTRACTS
    # ========================================

    contracts = sort_contracts(
        list(contract_spreads.keys())
    )

    continuous_list = []

    previous_roll_date = None

    # ========================================
    # LOOP CONTRACTS
    # ========================================

    for contract in contracts:

        print(f"Processing: {contract}")

        year, month = parse_contract(contract)

        roll_date = get_roll_date(
            year,
            month
        )

        df = contract_spreads[contract].copy()

        # ====================================
        # DATE FILTERING
        # ====================================

        if previous_roll_date is not None:

            df = df[
                df["datetime"]
                > previous_roll_date
            ]

        df = df[
            df["datetime"]
            <= roll_date
        ]

        # ====================================
        # ADD METADATA
        # ====================================

        df["active_contract"] = contract

        df["roll_date"] = roll_date

        continuous_list.append(df)

        previous_roll_date = roll_date

    # ========================================
    # CONCAT ALL CONTRACTS
    # ========================================

    continuous_df = pd.concat(
        continuous_list,
        ignore_index=True
    )

    # ========================================
    # SORT + REMOVE DUPLICATES
    # ========================================

    continuous_df = (
        continuous_df
        .sort_values("datetime")
        .drop_duplicates("datetime")
    )

    print(
        f"Continuous rows: {len(continuous_df)}"
    )

    return continuous_df