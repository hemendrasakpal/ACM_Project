# ============================================
# FILE: src/performance.py
# ============================================

import numpy as np
import pandas as pd


# ============================================
# CAGR
# ============================================

def calculate_cagr(
    equity_curve,
    periods_per_year=252
):

    total_periods = len(equity_curve)

    years = total_periods / periods_per_year

    ending_value = equity_curve.iloc[-1]

    cagr = (
        ending_value
        ** (1 / years)
    ) - 1

    return cagr


# ============================================
# SHARPE RATIO
# ============================================

def calculate_sharpe(
    returns,
    risk_free_rate=0,
    periods_per_year=252
):

    excess_returns = (
        returns
        - risk_free_rate
    )

    sharpe = (
        excess_returns.mean()
        / excess_returns.std()
    ) * np.sqrt(periods_per_year)

    return sharpe


# ============================================
# MAX DRAWDOWN
# ============================================

def calculate_drawdown(
    equity_curve
):

    running_max = equity_curve.cummax()

    drawdown = (
        equity_curve
        - running_max
    ) / running_max

    max_drawdown = drawdown.min()

    return max_drawdown


# ============================================
# VOLATILITY
# ============================================

def calculate_volatility(
    returns,
    periods_per_year=252
):

    volatility = (
        returns.std()
        * np.sqrt(periods_per_year)
    )

    return volatility


# ============================================
# PROFIT FACTOR
# ============================================

def calculate_profit_factor(
    returns
):

    gross_profit = (
        returns[returns > 0]
        .sum()
    )

    gross_loss = abs(
        returns[returns < 0]
        .sum()
    )

    if gross_loss == 0:
        return np.nan

    return gross_profit / gross_loss


# ============================================
# PERFORMANCE SUMMARY
# ============================================

def performance_summary(
    df
):

    returns = (
        df["strategy_returns"]
        .dropna()
    )

    equity_curve = (
        df["equity_curve"]
        .dropna()
    )

    summary = {

        "CAGR":
            calculate_cagr(
                equity_curve
            ),

        "Sharpe":
            calculate_sharpe(
                returns
            ),

        "Volatility":
            calculate_volatility(
                returns
            ),

        "Max Drawdown":
            calculate_drawdown(
                equity_curve
            ),

        "Profit Factor":
            calculate_profit_factor(
                returns
            ),

        "Total Trades":
            (
                df["strategy_returns"]
                != 0
            ).sum()
    }

    return pd.DataFrame([summary])