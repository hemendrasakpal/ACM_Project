# ============================================
# FILE: src/indicators.py
# ============================================

import numpy as np
import pandas as pd
from statsmodels.tsa.stattools import adfuller


# ============================================
# Z-SCORE
# ============================================

def calculate_zscore(
    df,
    column="spread_abs",
    window=100
):

    print("Calculating Z-Score...")

    df["rolling_mean"] = (
        df[column]
        .rolling(window)
        .mean()
    )

    df["rolling_std"] = (
        df[column]
        .rolling(window)
        .std()
    )

    df["zscore"] = (
        (df[column] - df["rolling_mean"])
        / df["rolling_std"]
    )

    return df


# ============================================
# BOLLINGER BANDS
# ============================================

def calculate_bollinger_bands(
    df,
    column="spread_abs",
    window=20,
    num_std=2
):

    print("Calculating Bollinger Bands...")

    df["bb_mean"] = (
        df[column]
        .rolling(window)
        .mean()
    )

    df["bb_std"] = (
        df[column]
        .rolling(window)
        .std()
    )

    df["bb_upper"] = (
        df["bb_mean"]
        + num_std * df["bb_std"]
    )

    df["bb_lower"] = (
        df["bb_mean"]
        - num_std * df["bb_std"]
    )

    return df


# ============================================
# MOMENTUM
# ============================================

def calculate_momentum(
    df,
    column="spread_abs",
    window=20
):

    print("Calculating Momentum...")

    df["momentum"] = (
        df[column]
        .diff(window)
    )

    return df


# ============================================
# VOLATILITY
# ============================================

def calculate_volatility(
    df,
    column="spread_abs",
    window=50
):

    print("Calculating Volatility...")

    returns = df[column].pct_change()

    df["volatility"] = (
        returns
        .rolling(window)
        .std()
    )

    return df


# ============================================
# HURST EXPONENT
# ============================================

def calculate_hurst(
    ts,
    max_lag=100
):

    lags = range(2, max_lag)

    tau = [
        np.sqrt(
            np.std(
                np.subtract(
                    ts[lag:],
                    ts[:-lag]
                )
            )
        )
        for lag in lags
    ]

    poly = np.polyfit(
        np.log(lags),
        np.log(tau),
        1
    )

    hurst = poly[0] * 2.0

    return hurst


# ============================================
# ADF TEST
# ============================================

def run_adf_test(
    series
):

    print("Running ADF Test...")

    result = adfuller(
        series.dropna()
    )

    output = {

        "ADF Statistic": result[0],
        "p-value": result[1],
        "Critical Values": result[4]
    }

    return output