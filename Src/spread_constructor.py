# ============================================
# FILE: Src/spread_constructor.py
# ============================================

import pandas as pd


# ============================================
# CALCULATE SPREAD
# ============================================

def calculate_spread(df):

    print("Calculating spread...")

    # ========================================
    # INE PRICE IN USD
    # ========================================

    df["ine_usd"] = (
        df["close_sc"]
        / df["usdcnh_close"]
    )

    # ========================================
    # ABSOLUTE SPREAD
    # ========================================

    df["spread_abs"] = (
        df["ine_usd"]
        - df["close_bz"]
    )

    # ========================================
    # PERCENTAGE SPREAD
    # ========================================

    df["spread_pct"] = (
        (df["ine_usd"] / df["close_bz"])
        - 1
    )

    return df


# ============================================
# CONTRACT STATISTICS
# ============================================

def calculate_contract_statistics(
    df,
    contract_name
):

    print(f"Calculating statistics: {contract_name}")

    stats = {

        "contract": contract_name,

        "start_date":
            df["datetime"].min(),

        "end_date":
            df["datetime"].max(),

        "spread_start":
            df["spread_abs"].iloc[0],

        "spread_end":
            df["spread_abs"].iloc[-1],

        "spread_mean":
            df["spread_abs"].mean(),

        "spread_min":
            df["spread_abs"].min(),

        "spread_max":
            df["spread_abs"].max(),

        "spread_std":
            df["spread_abs"].std(),

        "total_rows":
            len(df)
    }

    return pd.DataFrame([stats])