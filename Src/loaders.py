# ============================================
# FILE: Src/loaders.py
# ============================================

import pandas as pd
from pathlib import Path


# ============================================
# LOAD USDCNH DATA
# ============================================

def load_usdcnh(path):

    print(f"Loading FX data: {path}")

    df = pd.read_csv(path)

    # Rename columns
    df.columns = [
        "datetime",
        "symbol",
        "open",
        "high",
        "low",
        "close"
    ]

    # Remove duplicate header row if present
    df = df.iloc[1:].copy()

    # Datetime conversion
    df["datetime"] = pd.to_datetime(df["datetime"])

    # Numeric conversion
    numeric_cols = ["open", "high", "low", "close"]

    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.sort_values("datetime")

    print(f"FX rows loaded: {len(df)}")

    return df


# ============================================
# LOAD INE CRUDE FILE
# ============================================

def load_sc_file(path):

    print(f"Loading SC file: {path}")

    # ========================================
    # READ EXCEL
    # ========================================

    raw_df = pd.read_excel(path, header=None)
    
    # Find and store header row here
    for i in range(10):

        row_values = raw_df.iloc[i].astype(str).str.lower().tolist()

        if ("datetime" in row_values or "时间" in row_values):
            header_row = i
            break

    print("Header row:", header_row)

    # Read the file again with the header row passed for column names
    df = pd.read_excel(
        path,
        header=header_row
    )

    # ========================================
    # STANDARDIZE COLUMN NAMES
    # ========================================

    df.columns = [
        str(c).lower().strip()
        for c in df.columns
    ]

    print(f"Columns: {df.columns.tolist()}")

    # ========================================
    # RENAME CHINESE/WIND COLUMNS
    # ========================================

    rename_map = {

        "时间": "datetime",

        "open (d)": "open",

        "high": "high",

        "low": "low",

        "close": "close",

        "volume (d)": "volume",

        "position": "oi"
    }

    df = df.rename(
        columns=rename_map
    )

    # ========================================
    # REMOVE DUPLICATE HEADER ROWS
    # ========================================

    df = df[
        df["datetime"].astype(str).str.lower()
        != "time"
    ]

    # ========================================
    # KEEP REQUIRED COLUMNS
    # ========================================

    required_cols = [

        "datetime",
        "open",
        "high",
        "low",
        "close",
        "volume",
        "oi"
    ]

    df = df[required_cols]

    # ========================================
    # DATETIME CONVERSION
    # ========================================

    df["datetime"] = pd.to_datetime(
        df["datetime"],
        errors="coerce"
    )

    # ========================================
    # REMOVE BAD ROWS
    # ========================================

    df = df.dropna(
        subset=["datetime"]
    )

    # ========================================
    # NUMERIC CONVERSION
    # ========================================

    numeric_cols = [

        "open",
        "high",
        "low",
        "close",
        "volume",
        "oi"
    ]

    for col in numeric_cols:

        df[col] = pd.to_numeric(
            df[col],
            errors="coerce"
        )

    # ========================================
    # SORT
    # ========================================

    df = df.sort_values(
        "datetime"
    )

    return df

# ============================================
# LOAD ALL BRENT CONTRACTS
# ============================================

def load_bz_contracts(folder_path):

    print(f"Loading Brent contracts from: {folder_path}")

    folder_path = Path(folder_path)

    print("BZ Path Exists:", folder_path.exists())

    contract_data = {}

    # ==================================================
    # RECURSIVELY FIND ALL EXCEL FILES
    # ==================================================

    files = sorted(
        folder_path.rglob("*.xlsx")
    )

    print(f"Total Excel files found: {len(files)}")

    # ==================================================
    # LOAD EACH CONTRACT
    # ==================================================

    for file in files:

        # ==============================================
        # CLEAN CONTRACT NAME
        # ==============================================

        contract_name = (
            file.stem
            .replace(".xlsx", "")
            .replace(".csv", "")
            .strip()
            .upper()
        )

        print(f"\nLoading contract: {contract_name}")

        try:

            # ==========================================
            # READ RAW EXCEL
            # ==========================================

            try:

                raw_df = pd.read_excel(
                    file,
                    header=None,
                    engine="openpyxl"
                )

            except Exception as e:

                print(
                    f"Failed reading workbook "
                    f"{contract_name}: {e}"
                )

                continue

            # ==========================================
            # DETECT HEADER ROW
            # ==========================================

            header_row = None

            for i in range(min(20, len(raw_df))):

                row_values = (
                    raw_df.iloc[i]
                    .astype(str)
                    .str.lower()
                    .str.strip()
                    .tolist()
                )

                if (
                    "datetime" in row_values
                    or "date" in row_values
                ):

                    header_row = i
                    break

            if header_row is None:

                print(
                    f"Could not detect header row "
                    f"for {contract_name}"
                )

                continue

            print(f"Header row: {header_row}")

            # ==========================================
            # READ DATAFRAME
            # ==========================================

            try:

                df = pd.read_excel(
                    file,
                    header=header_row,
                    engine="openpyxl"
                )

            except Exception as e:

                print(
                    f"Failed parsing sheet "
                    f"{contract_name}: {e}"
                )

                continue

            # ==========================================
            # STANDARDIZE COLUMN NAMES
            # ==========================================

            df.columns = [

                str(c).lower().strip()

                for c in df.columns
            ]

            print(f"Columns: {df.columns.tolist()}")

            # ==========================================
            # REMOVE FULLY EMPTY ROWS
            # ==========================================

            df = df.dropna(how="all")

            # ==========================================
            # VALIDATE REQUIRED COLUMNS
            # ==========================================

            required_cols = [

                "date",
                "time",
                "open",
                "high",
                "low",
                "close"
            ]

            missing_cols = [

                col for col in required_cols
                if col not in df.columns
            ]

            if missing_cols:

                print(
                    f"Missing columns in "
                    f"{contract_name}: {missing_cols}"
                )

                continue

            # ==========================================
            # CREATE DATETIME COLUMN
            # ==========================================

            df["datetime"] = pd.to_datetime(

                df["date"]
                .astype(str)
                .str.strip()

                + " "

                + df["time"]
                .astype(str)
                .str.strip(),

                format="mixed",
                errors="coerce"
            )

            # ==========================================
            # REMOVE BAD DATETIME ROWS
            # ==========================================

            before_rows = len(df)

            df = df.dropna(
                subset=["datetime"]
            )

            after_rows = len(df)

            print(
                f"Removed "
                f"{before_rows - after_rows} "
                f"bad datetime rows"
            )

            # ==========================================
            # NUMERIC CONVERSION
            # ==========================================

            numeric_cols = [

                "open",
                "high",
                "low",
                "close"
            ]

            for col in numeric_cols:

                df[col] = pd.to_numeric(
                    df[col],
                    errors="coerce"
                )

            # ==========================================
            # SORT
            # ==========================================

            df = df.sort_values(
                "datetime"
            )

            # ==========================================
            # ADD METADATA
            # ==========================================

            df["contract"] = contract_name

            # ==========================================
            # STORE
            # ==========================================

            contract_data[contract_name] = df

            print(
                f"{contract_name} rows loaded: "
                f"{len(df)}"
            )

        except Exception as e:

            print(
                f"Unexpected error loading "
                f"{contract_name}: {e}"
            )

    print(
        f"\nTotal contracts loaded: "
        f"{len(contract_data)}"
    )

    return contract_data