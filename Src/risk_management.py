# ============================================
# FILE: src/risk_management.py
# ============================================

import numpy as np


# ============================================
# VOLATILITY TARGETING
# ============================================

def apply_volatility_targeting(
    df,
    position_column,
    volatility_column="volatility",
    target_vol=0.01
):

    print("Applying volatility targeting...")

    scaling_factor = (
        target_vol
        / df[volatility_column]
    )

    scaling_factor = scaling_factor.clip(
        upper=5
    )

    df[f"{position_column}_scaled"] = (

        df[position_column]
        * scaling_factor

    )

    return df


# ============================================
# STOP LOSS
# ============================================

def apply_stop_loss(
    df,
    position_column,
    max_loss=-0.05
):

    print("Applying stop loss...")

    cumulative_returns = (
        1 + df["strategy_returns"]
    ).cumprod()

    rolling_peak = (
        cumulative_returns.cummax()
    )

    drawdown = (
        cumulative_returns
        - rolling_peak
    ) / rolling_peak

    stop_trigger = (
        drawdown < max_loss
    )

    df.loc[
        stop_trigger,
        position_column
    ] = 0

    return df