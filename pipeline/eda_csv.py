
from pathlib import Path

import pandas as pd
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt


# Project paths
PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"

INPUT_FILE = DATA_DIR / "crypto_market_cleaned.csv"
EDA_DIR = PROJECT_DIR / "eda_output"


STABLECOINS = {
    "USDT", "USDC", "DAI", "BUSD",
    "TUSD", "USDE", "USDS", "FDUSD"
}


def run_eda():

    print("\n========== BLACKCOIN EXPLORATORY DATA ANALYSIS ==========\n")

    # Load cleaned dataset
    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            "Cleaned CSV not found. Run python -m pipeline.run_csv first."
        )

    df = pd.read_csv(INPUT_FILE)

    EDA_DIR.mkdir(parents=True, exist_ok=True)

    print("Dataset shape:", df.shape)

    # Convert important columns to numeric
    numeric_columns = [
        "current_price",
        "market_cap",
        "total_volume",
        "price_change_percentage_24h",
        "volatility_pct",
        "liquidity_ratio",
    ]

    for column in numeric_columns:
        if column in df.columns:
            df[column] = pd.to_numeric(
                df[column],
                errors="coerce"
            )

    # --------------------------------------------------
    # QUESTION 1: What is the overall market condition?
    # --------------------------------------------------

    print("\nQUESTION 1: What is the overall market condition?")

    returns = df["price_change_percentage_24h"].dropna()

    print("Average 24h price change:", round(returns.mean(), 2), "%")
    print("Median 24h price change:", round(returns.median(), 2), "%")
    print("Highest 24h gain:", round(returns.max(), 2), "%")
    print("Lowest 24h change:", round(returns.min(), 2), "%")

    gainers = (returns > 0).sum()
    losers = (returns < 0).sum()

    print("Gaining assets:", gainers)
    print("Losing assets:", losers)

    # Plot 1: Distribution of 24h returns
    plt.figure(figsize=(10, 6))

    plt.hist(
        returns,
        bins=15,
        edgecolor="black"
    )

    plt.axvline(
        returns.mean(),
        linestyle="--",
        label="Average return"
    )

    plt.title("Distribution of Cryptocurrency 24h Returns")
    plt.xlabel("24h Price Change (%)")
    plt.ylabel("Number of Cryptocurrencies")
    plt.legend()
    plt.tight_layout()

    plt.savefig(EDA_DIR / "return_distribution.png")
    plt.close()

    # --------------------------------------------------
    # QUESTION 2: Which coins are most volatile?
    # --------------------------------------------------

    print("\nQUESTION 2: Which cryptocurrencies are most volatile?")

    top_volatility = df.nlargest(
        10,
        "volatility_pct"
    )[["name", "symbol", "volatility_pct"]]

    print(top_volatility.to_string(index=False))

    # Plot 2: Top 10 volatile cryptocurrencies
    plt.figure(figsize=(11, 6))

    plt.bar(
        top_volatility["symbol"],
        top_volatility["volatility_pct"]
    )

    plt.axhline(
        10,
        linestyle="--",
        label="10% alert threshold"
    )

    plt.title("Top 10 Cryptocurrencies by Volatility")
    plt.xlabel("Cryptocurrency")
    plt.ylabel("Volatility (%)")
    plt.legend()
    plt.tight_layout()

    plt.savefig(EDA_DIR / "top_volatility.png")
    plt.close()

    # --------------------------------------------------
    # QUESTION 3: Is market capitalization related
    # to trading volume?
    # --------------------------------------------------

    print("\nQUESTION 3: Is market cap related to volume?")

    relationship = df[
        ["market_cap", "total_volume"]
    ].dropna()

    correlation = relationship[
        "market_cap"
    ].corr(relationship["total_volume"])

    print("Market cap-volume correlation:", round(correlation, 3))

    # Plot 3: Market cap vs volume
    plt.figure(figsize=(9, 6))

    plt.scatter(
        relationship["market_cap"],
        relationship["total_volume"]
    )

    plt.xscale("log")
    plt.yscale("log")

    plt.title("Market Capitalization vs Trading Volume")
    plt.xlabel("Market Capitalization (log scale)")
    plt.ylabel("24h Trading Volume (log scale)")
    plt.tight_layout()

    plt.savefig(EDA_DIR / "market_cap_vs_volume.png")
    plt.close()

    # --------------------------------------------------
    # QUESTION 4: How much market capitalization
    # is concentrated in the top 5 assets?
    # --------------------------------------------------

    print("\nQUESTION 4: How concentrated is the market?")

    sorted_market = df.sort_values(
        "market_cap",
        ascending=False
    )

    total_market_cap = df["market_cap"].sum()

    top_5_market_cap = sorted_market.head(5)["market_cap"].sum()

    concentration = (
        top_5_market_cap / total_market_cap * 100
        if total_market_cap > 0 else 0
    )

    print("Top 5 market cap share:", round(concentration, 2), "%")

    # --------------------------------------------------
    # QUESTION 5: How do stablecoins compare?
    # --------------------------------------------------

    print("\nQUESTION 5: How do stablecoins compare?")

    df["is_stablecoin"] = (
        df["symbol"].str.upper().isin(STABLECOINS)
    )

    stablecoins = df[df["is_stablecoin"]]
    other_coins = df[~df["is_stablecoin"]]

    print("Stablecoins:", len(stablecoins))
    print("Other cryptocurrencies:", len(other_coins))

    if not stablecoins.empty:
        print(
            "Average stablecoin 24h change:",
            round(
                stablecoins["price_change_percentage_24h"].mean(),
                3
            ),
            "%"
        )

    # --------------------------------------------------
    # Additional analysis: Missing values and outliers
    # --------------------------------------------------

    print("\nADDITIONAL DATA QUALITY ANALYSIS")

    print("\nMissing values:")
    print(df.isnull().sum().to_string())

    print("\nIQR outlier analysis:")

    for column in ["current_price", "market_cap", "total_volume"]:

        values = df[column].dropna()

        if values.empty:
            continue

        q1 = values.quantile(0.25)
        q3 = values.quantile(0.75)

        iqr = q3 - q1

        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr

        outliers = values[
            (values < lower) | (values > upper)
        ]

        print(column, "outliers:", len(outliers))

    # --------------------------------------------------
    # Save summary statistics
    # --------------------------------------------------

    summary = df[numeric_columns].describe()

    summary.to_csv(
        EDA_DIR / "summary_statistics.csv"
    )

    print("\nEDA OUTPUT FILES:")

    for file in EDA_DIR.iterdir():
        print(file.name)

    print("\nEDA COMPLETED SUCCESSFULLY!")


if __name__ == "__main__":
    run_eda()
