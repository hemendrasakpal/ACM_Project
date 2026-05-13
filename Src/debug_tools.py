# ============================================
# FILE: src/debug_tools.py
# ============================================

import matplotlib.pyplot as plt


# ============================================
# PLOT CONTRACT SWITCHES
# ============================================

def plot_contract_switches(df):

    plt.figure(figsize=(15,6))

    plt.plot(

        df["datetime"],

        df["spread_abs"]

    )

    switches = (

        df["active_contract"]
        !=
        df["active_contract"].shift(1)

    )

    roll_points = df[switches]

    for _, row in roll_points.iterrows():

        plt.axvline(

            row["datetime"],

            linestyle="--",

            alpha=0.5

        )

    plt.title(
        "Continuous Spread with Roll Points"
    )

    plt.show()