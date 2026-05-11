# ============================================
# FILE: src/backtester.py
# ============================================

import pandas as pd


# ============================================
# RUN BACKTEST
# ============================================

def run_backtest(
    df,
    position_column,
    spread_column="spread_abs",
    transaction_cost=0.0005
):

    print(
        f"Backtesting: {position_column}"
    )

    # ========================================
    # RETURNS
    # ========================================

    df["spread_returns"] = (
        df[spread_column]
        .pct_change()
    )

    # ========================================
    # STRATEGY RETURNS
    # ========================================

    df["strategy_returns"] = (
        df[position_column]
        .shift(1)
        * df["spread_returns"]
    )

    # ========================================
    # TRANSACTION COSTS
    # ========================================

    trades = (
        df[position_column]
        .diff()
        .abs()
    )

    cost = trades * transaction_cost

    df["strategy_returns"] = (
        df["strategy_returns"]
        - cost
    )

    # ========================================
    # EQUITY CURVE
    # ========================================

    df["equity_curve"] = (
        1
        + df["strategy_returns"]
    ).cumprod()

    return df