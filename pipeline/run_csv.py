
from pathlib import Path
import pandas as pd

# Import extraction first so .env is loaded
from .extract import extract_markets
from .validate import validate_markets
from .transform import transform_markets


# Project directories
PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"

OUTPUT_FILE = DATA_DIR / "crypto_market_cleaned.csv"
REJECTED_FILE = DATA_DIR / "rejected_records.csv"


def run_csv_pipeline():

    print("\n========== BLACKCOIN CSV ETL PIPELINE ==========\n")

    # STEP 1: EXTRACT
    print("STEP 1: Extracting data from CoinGecko...")

    raw_data = extract_markets(50)

    print("Raw records:", len(raw_data))

    # STEP 2: VALIDATE
    print("\nSTEP 2: Validating records with Pydantic...")

    valid_coins, rejected_coins = validate_markets(raw_data)

    print("Valid records:", len(valid_coins))
    print("Rejected records:", len(rejected_coins))

    # Save rejected records for inspection
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    if rejected_coins:
        pd.DataFrame(rejected_coins).to_csv(
            REJECTED_FILE,
            index=False
        )
        print("Rejected records saved:", REJECTED_FILE)

    # Stop if nothing passed validation
    if not valid_coins:
        raise ValueError("No valid cryptocurrency records found")

    # STEP 3: TRANSFORM
    print("\nSTEP 3: Cleaning and transforming with Pandas...")

    df = transform_markets(valid_coins)

    print("Transformed rows:", len(df))
    print("Transformed columns:", len(df.columns))

    # Remove any duplicate IDs as an additional safeguard
    before_deduplication = len(df)

    df = df.drop_duplicates(
        subset=["id"],
        keep="last"
    )

    print(
        "Duplicate rows removed:",
        before_deduplication - len(df)
    )

    # STEP 4: LOAD TO CSV
    print("\nSTEP 4: Saving cleaned dataset to CSV...")

    # Overwrite the latest snapshot instead of appending duplicates
    df.to_csv(
        OUTPUT_FILE,
        index=False
    )

    print("CSV saved:", OUTPUT_FILE)

    # STEP 5: RELOAD AND VERIFY
    print("\nSTEP 5: Reloading CSV with Pandas...")

    reloaded_df = pd.read_csv(OUTPUT_FILE)

    print("Reloaded rows:", len(reloaded_df))
    print("Reloaded columns:", len(reloaded_df.columns))

    print(
        "Duplicate IDs after reload:",
        reloaded_df["id"].duplicated().sum()
    )

    print("\n========== PIPELINE SUMMARY ==========")

    print("Extracted:", len(raw_data))
    print("Valid:", len(valid_coins))
    print("Rejected:", len(rejected_coins))
    print("Saved:", len(reloaded_df))
    print(
        "Volatility alerts:",
        int(reloaded_df["is_volatility_alert"].sum())
    )

    print("\nTop 5 cryptocurrencies:")

    print(
        reloaded_df[
            ["name", "symbol", "current_price", "market_cap"]
        ].head().to_string(index=False)
    )

    print("\nCSV ETL PIPELINE COMPLETED SUCCESSFULLY!")


if __name__ == "__main__":
    run_csv_pipeline()
