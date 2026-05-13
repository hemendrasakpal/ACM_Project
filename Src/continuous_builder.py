# ============================================
# FILE: src/continuous_builder.py
# ============================================

import pandas as pd

from Src.contract_metadata import (

    parse_contract,

    get_calendar_roll_date,

    get_expiry_roll_date,

    sort_contracts
)


# ============================================
# BUILD CONTINUOUS SERIES
# ============================================

def build_continuous_series(

    contract_spreads,

    roll_type="calendar"
):

    print(
        f"Building continuous series: {roll_type}"
    )

    contracts = sort_contracts(
        list(contract_spreads.keys())
    )

    continuous_list = []

    previous_roll_date = None

    roll_dates = {}

    for contract in contracts:

        print(f"Processing: {contract}")

        year, month = parse_contract(
            contract
        )

        # ====================================
        # DETERMINE ROLL DATE
        # ====================================

        if roll_type == "calendar":

            roll_date = (
                get_calendar_roll_date(
                    year,
                    month
                )
            )

        elif roll_type == "expiry":

            roll_date = (
                get_expiry_roll_date(
                    contract
                )
            )

        else:

            raise ValueError(
                f"Invalid roll type: {roll_type}"
            )

        roll_dates[contract] = roll_date

        df = (
            contract_spreads[contract]
            .copy()
        )

        # ====================================
        # FILTER DATE RANGE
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

        df["roll_type"] = roll_type

        continuous_list.append(df)

        previous_roll_date = roll_date

    # ========================================
    # CONCAT
    # ========================================

    continuous_df = pd.concat(
        continuous_list,
        ignore_index=True
    )

    continuous_df = (
        continuous_df
        .sort_values("datetime")
        .drop_duplicates("datetime")
    )

    print(
        f"{roll_type} rows: {len(continuous_df)}"
    )

    return continuous_df, roll_dates