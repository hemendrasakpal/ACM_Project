# ============================================
# FILE: src/backtester.py
# ============================================

import pandas as pd
import numpy as np


# ============================================
# RUN BACKTEST
# ============================================

def run_backtest(

    df,

    position_column,

    spread_column="spread_abs",

    initial_capital=1_000_000,

    target_vol=0.15,

    transaction_cost=0.0005,

    annualization=252

):

    print(
        f"Backtesting: {position_column}"
    )

    df = df.copy()

    # ========================================
    # SPREAD RETURNS
    # ========================================

    df["spread_return"] = (

        df[spread_column]
        .pct_change()

    )

    # ========================================
    # CLEAN
    # ========================================

    df["spread_return"] = (

        df["spread_return"]

        .replace([np.inf, -np.inf], np.nan)

        .fillna(0)

    )

    # ========================================
    # REALIZED VOL
    # ========================================

    rolling_vol = (

        df["spread_return"]

        .rolling(100)

        .std()

        * np.sqrt(annualization)

    )

    # ========================================
    # VOL TARGETING
    # ========================================

    vol_scalar = (

        target_vol

        / rolling_vol

    )

    # ========================================
    # CLIP EXTREME LEVERAGE
    # ========================================

    vol_scalar = vol_scalar.clip(

        lower=0,

        upper=5

    )

    vol_scalar = vol_scalar.fillna(0)

    # ========================================
    # STRATEGY POSITION
    # ========================================

    strategy_position = (

        df[position_column]

        .shift(1)

        .fillna(0)

    )

    # ========================================
    # RISK-ADJUSTED POSITION
    # ========================================

    df["scaled_position"] = (

        strategy_position

        * vol_scalar

    )

    # ========================================
    # STRATEGY RETURNS
    # ========================================

    df["strategy_returns"] = (

        df["scaled_position"]

        * df["spread_return"]

    )

    # ========================================
    # TRANSACTION COSTS
    # ========================================

    trades = (

        df["scaled_position"]

        .diff()

        .abs()

        .fillna(0)

    )

    costs = (

        trades

        * transaction_cost

    )

    df["strategy_returns"] = (

        df["strategy_returns"]

        - costs

    )

    # ========================================
    # EQUITY CURVE
    # ========================================

    df["equity_curve"] = (

        1

        + df["strategy_returns"]

    ).cumprod()

    # ========================================
    # PORTFOLIO VALUE
    # ========================================

    df["portfolio_value"] = (

        initial_capital

        * df["equity_curve"]

    )

    return df
