# ============================================
# FILE: src/roll_adjustment.py
# ============================================

import pandas as pd

from Src.contract_metadata import (
    sort_contracts
)


# ============================================
# BACKWARD ADJUSTED SERIES
# ============================================

def build_backward_adjusted_series(

    contract_spreads,

    roll_dates,

    spread_column="spread_abs"
):

    print(
        "Building backward adjusted series..."
    )

    contracts = sort_contracts(
        list(contract_spreads.keys())
    )

    adjusted_list = []

    cumulative_adjustment = 0

    previous_roll_date = None

    for i in range(len(contracts)):

        contract = contracts[i]

        df = (
            contract_spreads[contract]
            .copy()
        )

        # ====================================
        # FILTER DATE RANGE
        # ====================================

        current_roll_date = roll_dates.get(
            contract
        )

        if previous_roll_date is not None:

            df = df[
                df["datetime"]
                > previous_roll_date
            ]

        if current_roll_date is not None:

            df = df[
                df["datetime"]
                <= current_roll_date
            ]

        # ====================================
        # APPLY ADJUSTMENT
        # ====================================

        df["adjusted_spread"] = (

            df[spread_column]

            + cumulative_adjustment

        )

        # ====================================
        # METADATA
        # ====================================

        df["active_contract"] = contract

        adjusted_list.append(df)

        # ====================================
        # CALCULATE ROLL GAP
        # ====================================

        if i < len(contracts) - 1:

            next_contract = contracts[i + 1]

            next_df = (
                contract_spreads[next_contract]
                .copy()
            )

            if current_roll_date is not None:

                current_slice = df[
                    df["datetime"]
                    <= current_roll_date
                ]

                next_slice = next_df[
                    next_df["datetime"]
                    >= current_roll_date
                ]

                if (

                    not current_slice.empty
                    and
                    not next_slice.empty

                ):

                    old_price = (

                        current_slice[
                            spread_column
                        ]
                        .iloc[-1]

                    )

                    new_price = (

                        next_slice[
                            spread_column
                        ]
                        .iloc[0]

                    )

                    roll_gap = (
                        old_price
                        - new_price
                    )

                    print(
                        f"{contract}"
                        f" -> {next_contract}"
                        f" | Gap: {roll_gap:.4f}"
                    )

                    cumulative_adjustment += (
                        roll_gap
                    )

        previous_roll_date = current_roll_date

    # ========================================
    # CONCAT
    # ========================================

    continuous_df = pd.concat(
        adjusted_list,
        ignore_index=True
    )

    continuous_df = (
        continuous_df
        .sort_values("datetime")
        .drop_duplicates("datetime")
    )

    print(
        f"Adjusted rows: {len(continuous_df)}"
    )

    return continuous_df