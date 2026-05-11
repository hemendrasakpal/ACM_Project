# ============================================
# FILE: src/regime_detection.py
# ============================================

import numpy as np
import pandas as pd


# ============================================
# VOLATILITY REGIME
# ============================================

def detect_volatility_regime(
    df,
    column="spread_abs",
    short_window=20,
    long_window=100
):

    print("Detecting volatility regimes...")

    returns = (
        df[column]
        .pct_change()
    )

    short_vol = (
        returns
        .rolling(short_window)
        .std()
    )

    long_vol = (
        returns
        .rolling(long_window)
        .std()
    )

    df["short_vol"] = short_vol
    df["long_vol"] = long_vol

    # ========================================
    # REGIME LABELS
    # ========================================

    df["vol_regime"] = np.where(
        short_vol > long_vol,
        "HIGH_VOL",
        "LOW_VOL"
    )

    return df


# ============================================
# TREND REGIME
# ============================================

def detect_trend_regime(
    df,
    column="spread_abs",
    fast_window=20,
    slow_window=100
):

    print("Detecting trend regimes...")

    fast_ma = (
        df[column]
        .rolling(fast_window)
        .mean()
    )

    slow_ma = (
        df[column]
        .rolling(slow_window)
        .mean()
    )

    df["fast_ma"] = fast_ma
    df["slow_ma"] = slow_ma

    df["trend_regime"] = np.where(
        fast_ma > slow_ma,
        "UPTREND",
        "DOWNTREND"
    )

    return df