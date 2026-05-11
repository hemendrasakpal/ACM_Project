# ============================================
# FILE: src/advanced_strategies.py
# ============================================

import numpy as np


# ============================================
# KALMAN MEAN REVERSION
# ============================================

def kalman_mean_reversion_strategy(
    df,
    entry=2,
    exit=0.5
):

    print(
        "Running Kalman Mean Reversion..."
    )

    df["kalman_position"] = 0

    # ========================================
    # LONG SPREAD
    # ========================================

    df.loc[
        df["kalman_zscore"] < -entry,
        "kalman_position"
    ] = 1

    # ========================================
    # SHORT SPREAD
    # ========================================

    df.loc[
        df["kalman_zscore"] > entry,
        "kalman_position"
    ] = -1

    # ========================================
    # EXIT
    # ========================================

    df.loc[
        df["kalman_zscore"].abs() < exit,
        "kalman_position"
    ] = 0

    # ========================================
    # FORWARD FILL
    # ========================================

    df["kalman_position"] = (
        df["kalman_position"]
        .replace(0, np.nan)
        .ffill()
        .fillna(0)
    )

    return df


# ============================================
# REGIME FILTERED STRATEGY
# ============================================

def regime_filtered_strategy(df):

    print(
        "Running Regime Filtered Strategy..."
    )

    df["regime_position"] = 0

    # ========================================
    # LOW VOL = MEAN REVERSION
    # ========================================

    low_vol_long = (

        (df["vol_regime"] == "LOW_VOL")
        &
        (df["zscore"] < -2)

    )

    low_vol_short = (

        (df["vol_regime"] == "LOW_VOL")
        &
        (df["zscore"] > 2)

    )

    # ========================================
    # HIGH VOL = MOMENTUM
    # ========================================

    high_vol_long = (

        (df["vol_regime"] == "HIGH_VOL")
        &
        (df["momentum"] > 0)

    )

    high_vol_short = (

        (df["vol_regime"] == "HIGH_VOL")
        &
        (df["momentum"] < 0)

    )

    # ========================================
    # SIGNALS
    # ========================================

    df.loc[
        low_vol_long,
        "regime_position"
    ] = 1

    df.loc[
        low_vol_short,
        "regime_position"
    ] = -1

    df.loc[
        high_vol_long,
        "regime_position"
    ] = 1

    df.loc[
        high_vol_short,
        "regime_position"
    ] = -1

    # ========================================
    # FORWARD FILL
    # ========================================

    df["regime_position"] = (

        df["regime_position"]

        .replace(0, np.nan)

        .ffill()

        .fillna(0)

    )

    return df