# ============================================
# FILE: src/kalman_filter.py
# ============================================

import numpy as np
import pandas as pd
from pykalman import KalmanFilter


# ============================================
# KALMAN FAIR VALUE ESTIMATION
# ============================================

def apply_kalman_filter(
    df,
    column="spread_abs"
):

    print("Applying Kalman Filter...")

    # ========================================
    # OBSERVATIONS
    # ========================================

    observations = (
        df[column]
        .fillna(method="ffill")
        .values
    )

    # ========================================
    # INITIALIZE FILTER
    # ========================================

    kf = KalmanFilter(

        transition_matrices=[1],

        observation_matrices=[1],

        initial_state_mean=0,

        initial_state_covariance=1,

        observation_covariance=1,

        transition_covariance=0.01
    )

    # ========================================
    # FIT FILTER
    # ========================================

    state_means, state_cov = kf.filter(
        observations
    )

    # ========================================
    # STORE RESULTS
    # ========================================

    df["kalman_mean"] = (
        state_means.flatten()
    )

    df["kalman_residual"] = (
        df[column]
        - df["kalman_mean"]
    )

    residual_std = (
        df["kalman_residual"]
        .rolling(100)
        .std()
    )

    df["kalman_zscore"] = (
        df["kalman_residual"]
        / residual_std
    )

    return df