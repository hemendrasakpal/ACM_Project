# ============================================
# FILE: main.py
# ============================================

import pandas as pd

# ============================================
# CONFIG
# ============================================

from Src.config import *

# ============================================
# DATA ENGINE
# ============================================

from Src.loaders import (
    load_sc_file,
    load_bz_contracts,
    load_usdcnh
)

from Src.timezone_alignment import (
    convert_sc_to_utc
)

from Src.merge_data import (
    merge_contracts
)

from Src.spread_constructor import (
    calculate_spread,
    calculate_contract_statistics
)

# ============================================
# FUTURES ENGINE
# ============================================

from Src.continuous_builder import (
    build_continuous_series
)

# ============================================
# INDICATORS
# ============================================

from Src.indicators import (
    calculate_zscore,
    calculate_bollinger_bands,
    calculate_momentum,
    calculate_volatility,
    run_adf_test
)

from Src.kalman_filter import (
    apply_kalman_filter
)

from Src.regime_detection import (
    detect_volatility_regime,
    detect_trend_regime
)

# ============================================
# STRATEGIES
# ============================================

from Src.strategies import (
    zscore_strategy,
    bollinger_strategy,
    momentum_strategy
)

from Src.advanced_strategies import (
    kalman_mean_reversion_strategy,
    regime_filtered_strategy
)

from Src.risk_management import (
    apply_volatility_targeting
)

# ============================================
# BACKTESTING
# ============================================

from Src.backtester import (
    run_backtest
)

from Src.performance import (
    performance_summary
)

# ============================================
# VISUALIZATION
# ============================================

from Src.visualization import (
    plot_equity_curve,
    plot_spread,
    plot_zscore
)


# ============================================
# MAIN PIPELINE
# ============================================

def main():

    print("=" * 60)
    print("INE BRENT SPREAD PROJECT")
    print("=" * 60)

    # ========================================
    # LOAD FX DATA
    # ========================================

    fx_df = load_usdcnh(FX_PATH)

    # ========================================
    # LOAD SC FILES
    # ========================================

    sc_files = [

        SC_DIR / "SC2024.xlsx",
        SC_DIR / "SC2025.xlsx",
        SC_DIR / "SC2026.xlsx"

    ]

    sc_dataframes = []

    for file in sc_files:

        df = load_sc_file(file)

        df = convert_sc_to_utc(df)

        sc_dataframes.append(df)

    # ========================================
    # COMBINE SC DATA
    # ========================================

    sc_df = pd.concat(
        sc_dataframes,
        ignore_index=True
    )

    sc_df = sc_df.sort_values(
        "datetime"
    )

    print(f"Combined SC rows: {len(sc_df)}")

    # ========================================
    # LOAD BRENT CONTRACTS
    # ========================================

    bz_contracts = load_bz_contracts(
        BZ_DIR
    )

    # ========================================
    # STORAGE
    # ========================================

    contract_spreads = {}

    all_statistics = []

    # ========================================
    # PROCESS EACH CONTRACT
    # ========================================

    for contract_name, bz_df in bz_contracts.items():

        print("=" * 40)
        print(f"PROCESSING: {contract_name}")
        print("=" * 40)

        try:

            # ====================================
            # MERGE
            # ====================================

            merged_df = merge_contracts(
                sc_df,
                bz_df,
                fx_df
            )

            # ====================================
            # SPREAD
            # ====================================

            spread_df = calculate_spread(
                merged_df
            )

            # ====================================
            # SAVE SPREAD
            # ====================================

            spread_path = (
                SPREADS_DIR
                / f"{contract_name}_spread.csv"
            )

            spread_df.to_csv(
                spread_path,
                index=False
            )

            # ====================================
            # STATISTICS
            # ====================================

            stats_df = (
                calculate_contract_statistics(
                    spread_df,
                    contract_name
                )
            )

            all_statistics.append(
                stats_df
            )

            # ====================================
            # STORE
            # ====================================

            contract_spreads[
                contract_name
            ] = spread_df

        except Exception as e:

            print(
                f"ERROR: {contract_name}"
            )

            print(e)

    # ========================================
    # COMBINE CONTRACT STATISTICS
    # ========================================

    statistics_df = pd.concat(
        all_statistics,
        ignore_index=True
    )

    statistics_df.to_csv(
        STATISTICS_DIR
        / "contract_statistics.csv",
        index=False
    )

    print("Contract statistics saved.")

    # ========================================
    # BUILD CONTINUOUS SERIES
    # ========================================

    continuous_df = (
        build_continuous_series(
            contract_spreads
        )
    )

    # ========================================
    # SAVE CONTINUOUS SERIES
    # ========================================

    continuous_df.to_csv(
        CONTINUOUS_DIR
        / "continuous_spread.csv",
        index=False
    )

    print("Continuous series saved.")

    # ========================================
    # BASIC INDICATORS
    # ========================================

    continuous_df = calculate_zscore(
        continuous_df
    )

    continuous_df = calculate_bollinger_bands(
        continuous_df
    )

    continuous_df = calculate_momentum(
        continuous_df
    )

    continuous_df = calculate_volatility(
        continuous_df
    )

    # ========================================
    # KALMAN FILTER
    # ========================================

    continuous_df = apply_kalman_filter(
        continuous_df
    )

    # ========================================
    # REGIME DETECTION
    # ========================================

    continuous_df = (
        detect_volatility_regime(
            continuous_df
        )
    )

    continuous_df = (
        detect_trend_regime(
            continuous_df
        )
    )

    # ========================================
    # SAVE FEATURE-ENRICHED DATA
    # ========================================

    continuous_df.to_csv(
        CONTINUOUS_DIR
        / "continuous_with_features.csv",
        index=False
    )

    print("Feature dataset saved.")

    # ========================================
    # STATIONARITY TEST
    # ========================================

    adf_result = run_adf_test(
        continuous_df["spread_abs"]
    )

    print("=" * 40)
    print("ADF TEST")
    print("=" * 40)

    for k, v in adf_result.items():

        print(f"{k}: {v}")

    # ========================================
    # BASIC STRATEGIES
    # ========================================

    continuous_df = zscore_strategy(
        continuous_df
    )

    continuous_df = bollinger_strategy(
        continuous_df
    )

    continuous_df = momentum_strategy(
        continuous_df
    )

    # ========================================
    # ADVANCED STRATEGIES
    # ========================================

    continuous_df = (
        kalman_mean_reversion_strategy(
            continuous_df
        )
    )

    continuous_df = (
        regime_filtered_strategy(
            continuous_df
        )
    )

    # ========================================
    # BACKTESTS
    # ========================================

    zscore_bt = run_backtest(
        continuous_df.copy(),
        "zscore_position"
    )

    bollinger_bt = run_backtest(
        continuous_df.copy(),
        "bollinger_position"
    )

    momentum_bt = run_backtest(
        continuous_df.copy(),
        "momentum_position"
    )

    kalman_bt = run_backtest(
        continuous_df.copy(),
        "kalman_position"
    )

    regime_bt = run_backtest(
        continuous_df.copy(),
        "regime_position"
    )

    # ========================================
    # VOLATILITY TARGETING
    # ========================================

    regime_bt = (
        apply_volatility_targeting(
            regime_bt,
            "regime_position"
        )
    )

    # ========================================
    # PERFORMANCE
    # ========================================

    zscore_perf = performance_summary(
        zscore_bt
    )

    bollinger_perf = performance_summary(
        bollinger_bt
    )

    momentum_perf = performance_summary(
        momentum_bt
    )

    kalman_perf = performance_summary(
        kalman_bt
    )

    regime_perf = performance_summary(
        regime_bt
    )

    # ========================================
    # PRINT PERFORMANCE
    # ========================================

    print("=" * 40)
    print("Z-SCORE PERFORMANCE")
    print("=" * 40)

    print(zscore_perf)

    print("=" * 40)
    print("BOLLINGER PERFORMANCE")
    print("=" * 40)

    print(bollinger_perf)

    print("=" * 40)
    print("MOMENTUM PERFORMANCE")
    print("=" * 40)

    print(momentum_perf)

    print("=" * 40)
    print("KALMAN PERFORMANCE")
    print("=" * 40)

    print(kalman_perf)

    print("=" * 40)
    print("REGIME PERFORMANCE")
    print("=" * 40)

    print(regime_perf)

    # ========================================
    # SAVE PERFORMANCE
    # ========================================

    zscore_perf.to_csv(
        BACKTEST_DIR
        / "zscore_performance.csv",
        index=False
    )

    bollinger_perf.to_csv(
        BACKTEST_DIR
        / "bollinger_performance.csv",
        index=False
    )

    momentum_perf.to_csv(
        BACKTEST_DIR
        / "momentum_performance.csv",
        index=False
    )

    kalman_perf.to_csv(
        BACKTEST_DIR
        / "kalman_performance.csv",
        index=False
    )

    regime_perf.to_csv(
        BACKTEST_DIR
        / "regime_performance.csv",
        index=False
    )

    print("Performance reports saved.")

    # ========================================
    # VISUALIZATION
    # ========================================

    plot_spread(
        continuous_df
    )

    plot_zscore(
        continuous_df
    )

    plot_equity_curve(
        zscore_bt,
        title="Z-Score Equity Curve"
    )

    # ========================================
    # PIPELINE COMPLETE
    # ========================================

    print("=" * 60)
    print("PIPELINE COMPLETE")
    print("=" * 60)


# ============================================
# ENTRY POINT
# ============================================

if __name__ == "__main__":

    main()