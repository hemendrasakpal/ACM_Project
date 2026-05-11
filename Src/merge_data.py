# ============================================
# FILE: Src/merge_data.py
# ============================================

import pandas as pd


# ============================================
# MERGE SC + BRENT + FX
# ============================================

def merge_contracts(
    sc_df,
    bz_df,
    fx_df,
    tolerance="1min"
):

    print("Merging datasets...")

    # ========================================
    # SORT DATA
    # ========================================

    sc_df = sc_df.sort_values("datetime")
    bz_df = bz_df.sort_values("datetime")
    fx_df = fx_df.sort_values("datetime")

    # ========================================
    # MERGE SC + BRENT
    # ========================================

    merged = pd.merge_asof(
        sc_df,
        bz_df,
        on="datetime",
        suffixes=("_sc", "_bz"),
        tolerance=pd.Timedelta(tolerance),
        direction="nearest"
    )

    # ========================================
    # MERGE FX
    # ========================================

    merged = pd.merge_asof(
        merged,
        fx_df[["datetime", "close"]],
        on="datetime",
        tolerance=pd.Timedelta(tolerance),
        direction="nearest"
    )

    merged = merged.rename(
        columns={
            "close": "usdcnh_close"
        }
    )

    # ========================================
    # DROP BAD ROWS
    # ========================================

    merged = merged.dropna(
        subset=[
            "close_sc",
            "close_bz",
            "usdcnh_close"
        ]
    )

    print(f"Merged rows: {len(merged)}")

    return merged