# ============================================
# FILE: Src/timezone_alignment.py
# ============================================

import pandas as pd


# ============================================
# CONVERT SC DATA FROM CST TO UTC
# ============================================

def convert_sc_to_utc(df):

    print("Converting SC timezone CST -> UTC")

    # Project requirement:
    # Shift backward by 8 hours 30 minutes

    df["datetime"] = (
        df["datetime"]
        - pd.Timedelta(hours=8, minutes=30)
    )

    return df