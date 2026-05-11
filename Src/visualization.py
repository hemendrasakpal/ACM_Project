# ============================================
# FILE: src/visualization.py
# ============================================

import matplotlib.pyplot as plt


# ============================================
# EQUITY CURVE
# ============================================

def plot_equity_curve(
    df,
    title="Equity Curve"
):

    plt.figure(figsize=(15, 6))

    plt.plot(
        df["datetime"],
        df["equity_curve"]
    )

    plt.title(title)

    plt.xlabel("Datetime")

    plt.ylabel("Equity")

    plt.grid(True)

    plt.show()


# ============================================
# SPREAD
# ============================================

def plot_spread(
    df,
    column="spread_abs"
):

    plt.figure(figsize=(15, 6))

    plt.plot(
        df["datetime"],
        df[column]
    )

    plt.title("Spread")

    plt.xlabel("Datetime")

    plt.ylabel(column)

    plt.grid(True)

    plt.show()


# ============================================
# Z-SCORE
# ============================================

def plot_zscore(df):

    plt.figure(figsize=(15, 6))

    plt.plot(
        df["datetime"],
        df["zscore"]
    )

    plt.axhline(2)

    plt.axhline(-2)

    plt.axhline(0)

    plt.title("Z-Score")

    plt.grid(True)

    plt.show()