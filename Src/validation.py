# ============================================
# FILE: src/validation.py
# ============================================

import pandas as pd


# ============================================
# CONTRACT PROGRESSION
# ============================================

def save_contract_progression(

        continuous_df,

        save_path

):
    progression = (

        continuous_df[
            [
                "datetime",
                "active_contract"
            ]
        ]

        .drop_duplicates()

    )

    progression.to_csv(

        save_path,

        index=False

    )

    print(
        f"Saved: {save_path}"
    )


# ============================================
# DUPLICATE CONTRACT CHECK
# ============================================

def save_duplicate_check(

        continuous_df,

        save_path

):
    duplicates = (

        continuous_df

        .groupby("datetime")

        ["active_contract"]

        .nunique()

        .reset_index()

    )

    duplicates.columns = [

        "datetime",

        "num_contracts"

    ]

    duplicate_rows = duplicates[
        duplicates["num_contracts"] > 1
        ]

    duplicate_rows.to_csv(

        save_path,

        index=False

    )

    print(
        f"Saved: {save_path}"
    )


# ============================================
# LARGE SPREAD JUMPS
# ============================================

def save_large_jumps(

        continuous_df,

        save_path,

        threshold=2

):
    df = continuous_df.copy()

    df["jump"] = (

        df["spread_abs"]

        .diff()

    )

    jumps = df[
        df["jump"].abs() > threshold
        ]

    jumps = jumps[
        [
            "datetime",
            "jump",
            "spread_abs",
            "active_contract"
        ]
    ]

    jumps.to_csv(

        save_path,

        index=False

    )

    print(
        f"Saved: {save_path}"
    )


# ============================================
# ROLL SUMMARY
# ============================================

def save_roll_summary(

        continuous_df,

        save_path

):
    switches = (

            continuous_df["active_contract"]

            !=

            continuous_df["active_contract"]
            .shift(1)

    )

    roll_points = continuous_df[
        switches
    ]

    summary = roll_points[
        [
            "datetime",
            "active_contract",
            "roll_type"
        ]
    ]

    summary.to_csv(

        save_path,

        index=False

    )

    print(
        f"Saved: {save_path}"
    )


# ============================================
# SPREAD STATISTICS
# ============================================

def save_spread_statistics(

        continuous_df,

        save_path

):
    stats = pd.DataFrame({

        "metric": [

            "mean",

            "std",

            "min",

            "max",

            "median",

            "skew",

            "kurtosis"

        ],

        "value": [

            continuous_df["spread_abs"].mean(),

            continuous_df["spread_abs"].std(),

            continuous_df["spread_abs"].min(),

            continuous_df["spread_abs"].max(),

            continuous_df["spread_abs"].median(),

            continuous_df["spread_abs"].skew(),

            continuous_df["spread_abs"].kurtosis()

        ]

    })

    stats.to_csv(

        save_path,

        index=False

    )

    print(
        f"Saved: {save_path}"
    )


# ============================================
# CORRELATION CHECK
# ============================================

def save_correlation_check(

        continuous_df,

        save_path

):
    corr = (

        continuous_df[
            [
                "ine_usd",
                "close_bz"
            ]
        ]

        .corr()

    )

    corr.to_csv(save_path)

    print(
        f"Saved: {save_path}"
    )


# ============================================
# CHECK JUMPS NEAR ROLLS
# ============================================

def save_jump_roll_overlap(

        continuous_df,

        save_path,

        threshold=2

):
    df = continuous_df.copy()

    # ========================================
    # LARGE JUMPS
    # ========================================

    df["jump"] = (

        df["spread_abs"]
        .diff()

    )

    jumps = df[
        df["jump"].abs() > threshold
        ].copy()

    # ========================================
    # ROLL POINTS
    # ========================================

    roll_switch = (

            df["active_contract"]

            !=

            df["active_contract"]
            .shift(1)

    )

    roll_dates = set(

        df[roll_switch]["datetime"]

    )

    # ========================================
    # FLAG ROLL JUMPS
    # ========================================

    jumps["is_roll_jump"] = (

        jumps["datetime"]

        .isin(roll_dates)

    )

    jumps.to_csv(

        save_path,

        index=False

    )

    print(
        f"Saved: {save_path}"
    )
