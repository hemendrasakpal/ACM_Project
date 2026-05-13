# ============================================
# FILE: src/liquidity_roll.py
# ============================================

import pandas as pd

from Src.contract_metadata import (
    sort_contracts
)


# ============================================
# FIND PERSISTENT ROLL DATE
# ============================================

def find_roll_date(

    current_df,

    next_df,

    metric="volume",

    confirmation_days=3,

    min_days_before_expiry=10,

    cooldown_days=20,

    last_roll_date=None

):

    # ========================================
    # DAILY LIQUIDITY
    # ========================================

    current_liq = (

        current_df
        .groupby(
            current_df["datetime"].dt.date
        )[metric]
        .mean()

    )

    next_liq = (

        next_df
        .groupby(
            next_df["datetime"].dt.date
        )[metric]
        .mean()

    )

    # ========================================
    # COMMON DATES
    # ========================================

    common_dates = (

        current_liq.index
        .intersection(
            next_liq.index
        )

    )

    common_dates = sorted(common_dates)

    consecutive = 0

    # ========================================
    # APPROX EXPIRY
    # ========================================

    approx_expiry = (

        current_df["datetime"]
        .max()
        .date()

    )

    # ========================================
    # LOOP DATES
    # ========================================

    for d in common_dates:

        # ====================================
        # DAYS TO EXPIRY
        # ====================================

        days_to_expiry = (

            approx_expiry

            - d

        ).days

        # ====================================
        # TOO EARLY TO ROLL
        # ====================================

        if days_to_expiry > min_days_before_expiry:

            continue

        # ====================================
        # NEGATIVE DAYS SAFETY
        # ====================================

        if days_to_expiry < 0:

            continue

        # ====================================
        # COOLDOWN FILTER
        # ====================================

        if last_roll_date is not None:

            gap = (

                pd.Timestamp(d)

                - last_roll_date

            ).days

            if gap < cooldown_days:

                continue

        # ====================================
        # LIQUIDITY CROSSOVER
        # ====================================

        if next_liq[d] > current_liq[d]:

            consecutive += 1

        else:

            consecutive = 0

        # ====================================
        # CONFIRMED ROLL
        # ====================================

        if consecutive >= confirmation_days:

            return pd.Timestamp(d)

    return None


# ============================================
# BUILD LIQUIDITY ROLL SERIES
# ============================================

def build_liquidity_roll_series(

    contract_spreads,

    metric="volume",

    confirmation_days=3,

    min_days_before_expiry=10,

    cooldown_days=20

):

    print(
        f"Building liquidity roll: {metric}"
    )

    # ========================================
    # SORT CONTRACTS
    # ========================================

    contracts = sort_contracts(
        list(contract_spreads.keys())
    )

    continuous_list = []

    roll_dates = {}

    current_start = None

    last_roll_date = None

    # ========================================
    # LOOP CONTRACT PAIRS
    # ========================================

    for i in range(len(contracts) - 1):

        current_contract = contracts[i]

        next_contract = contracts[i + 1]

        print("=" * 50)

        print(
            f"{current_contract}"
            f" -> {next_contract}"
        )

        current_df = (
            contract_spreads[current_contract]
            .copy()
        )

        next_df = (
            contract_spreads[next_contract]
            .copy()
        )

        # ====================================
        # SORT DATA
        # ====================================

        current_df = current_df.sort_values(
            "datetime"
        )

        next_df = next_df.sort_values(
            "datetime"
        )

        # ====================================
        # FIND ROLL DATE
        # ====================================

        roll_date = find_roll_date(

            current_df,

            next_df,

            metric=metric,

            confirmation_days=confirmation_days,

            min_days_before_expiry=min_days_before_expiry,

            cooldown_days=cooldown_days,

            last_roll_date=last_roll_date

        )

        # ====================================
        # FALLBACK
        # ====================================

        if roll_date is None:

            print(
                "WARNING: No liquidity crossover found."
            )

            roll_date = (

                current_df["datetime"]
                .max()

            )

        print(f"Roll Date: {roll_date}")

        # ====================================
        # STORE ROLL DATE
        # ====================================

        roll_dates[current_contract] = (
            roll_date
        )

        last_roll_date = roll_date

        # ====================================
        # FILTER WINDOW
        # ====================================

        if current_start is not None:

            current_df = current_df[
                current_df["datetime"]
                > current_start
            ]

        current_df = current_df[
            current_df["datetime"]
            <= roll_date
        ]

        # ====================================
        # EMPTY SAFETY
        # ====================================

        if current_df.empty:

            print(
                f"WARNING: Empty window "
                f"for {current_contract}"
            )

            continue

        # ====================================
        # METADATA
        # ====================================

        current_df["active_contract"] = (
            current_contract
        )

        current_df["roll_type"] = (
            f"{metric}_roll"
        )

        continuous_list.append(
            current_df
        )

        # ====================================
        # MOVE FORWARD
        # ====================================

        current_start = (

            roll_date

            + pd.Timedelta(seconds=1)

        )

    # ========================================
    # FINAL CONTRACT
    # ========================================

    last_contract = contracts[-1]

    print("=" * 50)

    print(
        f"FINAL CONTRACT: {last_contract}"
    )

    last_df = (
        contract_spreads[last_contract]
        .copy()
    )

    last_df = last_df.sort_values(
        "datetime"
    )

    if current_start is not None:

        last_df = last_df[
            last_df["datetime"]
            > current_start
        ]

    # ========================================
    # FINAL EMPTY SAFETY
    # ========================================

    if not last_df.empty:

        last_df["active_contract"] = (
            last_contract
        )

        last_df["roll_type"] = (
            f"{metric}_roll"
        )

        continuous_list.append(last_df)

    # ========================================
    # CONCAT
    # ========================================

    continuous_df = pd.concat(

        continuous_list,

        ignore_index=True

    )

    # ========================================
    # FINAL CLEANING
    # ========================================

    continuous_df = (

        continuous_df

        .sort_values("datetime")

        .groupby("datetime")

        .last()

        .reset_index()

    )

    # ========================================
    # VALIDATE DUPLICATES
    # ========================================

    duplicate_check = (

        continuous_df
        .groupby("datetime")
        ["active_contract"]
        .nunique()

    )

    bad_rows = duplicate_check[
        duplicate_check > 1
    ]

    if len(bad_rows) > 0:

        print(
            "WARNING: Duplicate contracts remain!"
        )

        print(bad_rows.head())

    print("=" * 50)

    print(
        f"Liquidity rows: "
        f"{len(continuous_df)}"
    )

    return continuous_df, roll_dates