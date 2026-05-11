# ============================================
# FILE: src/strategies.py
# ============================================

import numpy as np


# ============================================
# Z-SCORE STRATEGY
# ============================================

def zscore_strategy(
    df,
    entry=2, #Todo
    exit=0.5
):

    print("Running Z-Score Strategy...")

    df["zscore_position"] = 0

    # Long spread
    df.loc[
        df["zscore"] < -entry,
        "zscore_position"
    ] = 1

    # Short spread
    df.loc[
        df["zscore"] > entry,
        "zscore_position"
    ] = -1

    # Exit
    df.loc[
        df["zscore"].abs() < exit,
        "zscore_position"
    ] = 0

    # Forward fill
    df["zscore_position"] = (
        df["zscore_position"]
        .replace(0, np.nan)
        .ffill()
        .fillna(0)
    )

    return df


# ============================================
# BOLLINGER STRATEGY
# ============================================

def bollinger_strategy(df):

    print("Running Bollinger Strategy...")

    df["bollinger_position"] = 0

    # Long
    df.loc[
        df["spread_abs"] < df["bb_lower"],
        "bollinger_position"
    ] = 1

    # Short
    df.loc[
        df["spread_abs"] > df["bb_upper"],
        "bollinger_position"
    ] = -1

    # Exit
    df.loc[
        (
            df["spread_abs"]
            >= df["bb_lower"]
        )
        &
        (
            df["spread_abs"]
            <= df["bb_upper"]
        ),
        "bollinger_position"
    ] = 0

    df["bollinger_position"] = (
        df["bollinger_position"]
        .replace(0, np.nan)
        .ffill()
        .fillna(0)
    )

    return df


# ============================================
# MOMENTUM STRATEGY
# ============================================

def momentum_strategy(df):

    print("Running Momentum Strategy...")

    df["momentum_position"] = 0

    # Long
    df.loc[
        df["momentum"] > 0,
        "momentum_position"
    ] = 1

    # Short
    df.loc[
        df["momentum"] < 0,
        "momentum_position"
    ] = -1

    return df