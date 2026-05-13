# ============================================
# FILE: src/performance.py
# ============================================

import pandas as pd
import numpy as np


# ============================================
# PERFORMANCE SUMMARY
# ============================================

def performance_summary(

    df,

    annualization=252

):

    returns = (

        df["strategy_returns"]

        .dropna()

    )

    equity = (

        df["equity_curve"]

        .dropna()

    )

    # ========================================
    # CAGR
    # ========================================

    total_return = (

        equity.iloc[-1]

        / equity.iloc[0]

    )

    years = (

        len(returns)

        / annualization

    )

    if total_return <= 0:

        cagr = np.nan

    else:

        cagr = (

            total_return

            ** (1 / years)

            - 1

        )

    # ========================================
    # SHARPE
    # ========================================

    sharpe = (

        returns.mean()

        / returns.std()

    ) * np.sqrt(annualization)

    # ========================================
    # VOLATILITY
    # ========================================

    volatility = (

        returns.std()

        * np.sqrt(annualization)

    )

    # ========================================
    # DRAWDOWN
    # ========================================

    running_max = (

        equity.cummax()

    )

    drawdown = (

        equity

        / running_max

        - 1

    )

    max_drawdown = drawdown.min()

    # ========================================
    # PROFIT FACTOR
    # ========================================

    gross_profit = (

        returns[returns > 0]
        .sum()

    )

    gross_loss = abs(

        returns[returns < 0]
        .sum()

    )

    if gross_loss == 0:

        profit_factor = np.nan

    else:

        profit_factor = (

            gross_profit

            / gross_loss

        )

    # ========================================
    # TOTAL TRADES
    # ========================================

    total_trades = (

        df["scaled_position"]

        .diff()

        .abs()

        .sum()

    )

    # ========================================
    # SUMMARY
    # ========================================

    summary = pd.DataFrame({

        "CAGR": [cagr],

        "Sharpe": [sharpe],

        "Volatility": [volatility],

        "Max Drawdown": [max_drawdown],

        "Profit Factor": [profit_factor],

        "Total Trades": [total_trades]

    })

    return summary
