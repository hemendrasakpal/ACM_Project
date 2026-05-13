# ============================================
# FILE: main.py
# ============================================

import pandas as pd

# ============================================
# CONFIG
# ============================================

from Src.config import *

# ============================================
# DATA LOADERS
# ============================================

from Src.loaders import (

    load_sc_file,

    load_bz_contracts,

    load_usdcnh

)

# ============================================
# DATA ENGINE
# ============================================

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
# DEBUG TOOLS
# ============================================

from Src.debug_tools import (
    plot_contract_switches
)

# ============================================
# VALIDATION
# ============================================

from Src.validation import (

    save_contract_progression,

    save_duplicate_check,

    save_large_jumps,

    save_roll_summary,

    save_spread_statistics,

    save_correlation_check,

    save_jump_roll_overlap

)

# ============================================
# CONTINUOUS SERIES
# ============================================

from Src.continuous_builder import (
    build_continuous_series
)

from Src.liquidity_roll import (
    build_liquidity_roll_series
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

# ============================================
# RISK MANAGEMENT
# ============================================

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

    plot_spread,

    plot_zscore,

    plot_equity_curve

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

    fx_df = load_usdcnh(
        FX_PATH
    )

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

        print(f"Loading SC file: {file}")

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

    print(
        f"Combined SC rows: {len(sc_df)}"
    )

    # ========================================
    # LOAD BRENT CONTRACTS
    # ========================================

    bz_contracts = load_bz_contracts(
        BZ_DIR
    )

    print(
        f"Loaded Brent contracts: "
        f"{len(bz_contracts)}"
    )

    # ========================================
    # STORAGE
    # ========================================

    contract_spreads = {}

    all_statistics = []

    # ========================================
    # PROCESS CONTRACTS
    # ========================================

    for contract_name, bz_df in bz_contracts.items():

        print("=" * 50)
        print(f"PROCESSING: {contract_name}")
        print("=" * 50)

        try:

            # ====================================
            # MERGE DATA
            # ====================================

            merged_df = merge_contracts(

                sc_df,

                bz_df,

                fx_df

            )

            # ====================================
            # CALCULATE SPREAD
            # ====================================

            spread_df = calculate_spread(
                merged_df
            )

            # ====================================
            # SAVE SPREAD
            # ====================================

            spread_df.to_csv(

                SPREADS_DIR
                / f"{contract_name}_spread.csv",

                index=False

            )

            # ====================================
            # CONTRACT STATISTICS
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
            # STORE SPREAD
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
    # SAVE CONTRACT STATISTICS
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

    print(
        "Contract statistics saved."
    )

    # ========================================
    # BUILD CONTINUOUS SERIES
    # ========================================

    print("=" * 60)
    print("BUILDING CONTINUOUS SERIES")
    print("=" * 60)

    # ========================================
    # CALENDAR ROLL
    # ========================================

    calendar_continuous, calendar_rolls = (

        build_continuous_series(

            contract_spreads,

            roll_type="calendar"

        )

    )

    # ========================================
    # EXPIRY ROLL
    # ========================================

    expiry_continuous, expiry_rolls = (

        build_continuous_series(

            contract_spreads,

            roll_type="expiry"

        )

    )

    # ========================================
    # VOLUME ROLL
    # ========================================

    volume_continuous, volume_rolls = (

        build_liquidity_roll_series(

            contract_spreads,

            metric="volume"

        )

    )

    # ========================================
    # OI ROLL
    # ========================================

    oi_continuous, oi_rolls = (

        build_liquidity_roll_series(

            contract_spreads,

            metric="oi"

        )

    )

    # ========================================
    # SAVE CONTINUOUS SERIES
    # ========================================

    calendar_continuous.to_csv(

        CONTINUOUS_DIR
        / "calendar_continuous.csv",

        index=False

    )

    expiry_continuous.to_csv(

        CONTINUOUS_DIR
        / "expiry_continuous.csv",

        index=False

    )

    volume_continuous.to_csv(

        CONTINUOUS_DIR
        / "volume_continuous.csv",

        index=False

    )

    oi_continuous.to_csv(

        CONTINUOUS_DIR
        / "oi_continuous.csv",

        index=False

    )

    print(
        "Continuous series saved."
    )

    # ========================================
    # PRIMARY RESEARCH SERIES
    # ========================================

    continuous_df = oi_continuous.copy()

    print(
        "Using OI continuous series"
    )

    # ========================================
    # VALIDATION EXPORTS
    # ========================================

    print("=" * 60)
    print("RUNNING VALIDATION EXPORTS")
    print("=" * 60)

    # ========================================
    # CONTRACT PROGRESSION
    # ========================================

    save_contract_progression(

        continuous_df,

        VALIDATION_DIR
        / "contract_progression.csv"

    )

    # ========================================
    # DUPLICATE CHECK
    # ========================================

    save_duplicate_check(

        continuous_df,

        VALIDATION_DIR
        / "duplicate_contracts.csv"

    )

    # ========================================
    # LARGE SPREAD JUMPS
    # ========================================

    save_large_jumps(

        continuous_df,

        VALIDATION_DIR
        / "large_spread_jumps.csv",

        threshold=2

    )

    # ========================================
    # ROLL SUMMARY
    # ========================================

    save_roll_summary(

        continuous_df,

        VALIDATION_DIR
        / "roll_summary.csv"

    )

    # ========================================
    # SPREAD STATISTICS
    # ========================================

    save_spread_statistics(

        continuous_df,

        VALIDATION_DIR
        / "spread_statistics.csv"

    )

    # ========================================
    # CORRELATION CHECK
    # ========================================

    save_correlation_check(

        continuous_df,

        VALIDATION_DIR
        / "correlation_check.csv"

    )

    save_jump_roll_overlap(

        continuous_df,

        VALIDATION_DIR
        / "jump_roll_overlap.csv"

    )

    print("=" * 60)
    print("VALIDATION EXPORTS COMPLETE")
    print("=" * 60)

    # ========================================
    # DEBUG VISUALIZATION
    # ========================================

    plot_contract_switches(
        continuous_df
    )

    # ========================================
    # INDICATORS
    # ========================================

    print("Calculating Z-Score...")

    continuous_df = calculate_zscore(
        continuous_df
    )

    print("Calculating Bollinger Bands...")

    continuous_df = calculate_bollinger_bands(
        continuous_df
    )

    print("Calculating Momentum...")

    continuous_df = calculate_momentum(
        continuous_df
    )

    print("Calculating Volatility...")

    continuous_df = calculate_volatility(
        continuous_df
    )

    # ========================================
    # KALMAN FILTER
    # ========================================

    print("Applying Kalman Filter...")

    continuous_df = apply_kalman_filter(
        continuous_df
    )

    # ========================================
    # REGIME DETECTION
    # ========================================

    print(
        "Detecting volatility regimes..."
    )

    continuous_df = (
        detect_volatility_regime(
            continuous_df
        )
    )

    print(
        "Detecting trend regimes..."
    )

    continuous_df = (
        detect_trend_regime(
            continuous_df
        )
    )

    # ========================================
    # SAVE FEATURE DATASET
    # ========================================

    continuous_df.to_csv(

        CONTINUOUS_DIR
        / "continuous_with_features.csv",

        index=False

    )

    print(
        "Feature dataset saved."
    )

    # ========================================
    # ADF TEST
    # ========================================

    print("Running ADF Test...")

    adf_result = run_adf_test(
        continuous_df["spread_abs"]
    )

    print("=" * 40)
    print("ADF TEST")
    print("=" * 40)

    for k, v in adf_result.items():

        print(f"{k}: {v}")

    # ========================================
    # STRATEGIES
    # ========================================

    print("Running Z-Score Strategy...")

    continuous_df = zscore_strategy(
        continuous_df
    )

    print("Running Bollinger Strategy...")

    continuous_df = bollinger_strategy(
        continuous_df
    )

    print("Running Momentum Strategy...")

    continuous_df = momentum_strategy(
        continuous_df
    )

    print(
        "Running Kalman Mean Reversion..."
    )

    continuous_df = (
        kalman_mean_reversion_strategy(
            continuous_df
        )
    )

    print(
        "Running Regime Filtered Strategy..."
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
    # VOL TARGETING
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

    print(
        "Performance reports saved."
    )

    # ========================================
    # PERFORMANCE PRINTS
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
    # COMPLETE
    # ========================================

    print("=" * 60)
    print("PIPELINE COMPLETE")
    print("=" * 60)


# ============================================
# ENTRY POINT
# ============================================

if __name__ == "__main__":

    main()