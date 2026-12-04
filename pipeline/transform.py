
import json
import os
import pandas as pd


COLUMNS = [
    "id",
    "symbol",
    "name",
    "image",
    "current_price",
    "high_24h",
    "low_24h",
    "total_volume",
    "market_cap",
    "market_cap_rank",
    "fully_diluted_valuation",
    "price_change_24h",
    "price_change_percentage_24h",
    "price_change_percentage_1h_in_currency",
    "price_change_percentage_7d_in_currency",
    "market_cap_change_24h",
    "market_cap_change_percentage_24h",
    "circulating_supply",
    "total_supply",
    "max_supply",
    "ath",
    "ath_change_percentage",
    "ath_date",
    "atl",
    "atl_change_percentage",
    "atl_date",
    "last_updated",
    "sparkline_in_7d",
]


def transform_markets(coins):

    df = pd.DataFrame(
        [coin.model_dump() for coin in coins],
        columns=COLUMNS
    )

    if df.empty:
        return df

    # Convert market rank to nullable integer
    df["market_cap_rank"] = df["market_cap_rank"].astype("Int64")

    # Convert sparkline dictionary into JSON text
    df["sparkline_in_7d"] = df["sparkline_in_7d"].apply(
        lambda value: json.dumps(value) if value else None
    )

    # Calculate 24-hour volatility spread
    df["volatility_spread"] = (
        df["high_24h"] - df["low_24h"]
    )

    # Calculate volatility percentage
    df["volatility_pct"] = (
        df["volatility_spread"] /
        df["low_24h"].where(df["low_24h"] > 0)
    ) * 100

    # Calculate liquidity ratio
    df["liquidity_ratio"] = (
        df["total_volume"] /
        df["market_cap"].where(df["market_cap"] > 0)
    )

    # Replace infinite values with missing values
    df["volatility_pct"] = df["volatility_pct"].replace(
        [float("inf"), float("-inf")],
        float("nan")
    )

    df["liquidity_ratio"] = df["liquidity_ratio"].replace(
        [float("inf"), float("-inf")],
        float("nan")
    )

    # Read volatility alert threshold from environment
    threshold = float(
        os.getenv("VOLATILITY_THRESHOLD", "10")
    )

    # Flag assets exceeding the volatility threshold
    df["is_volatility_alert"] = (
        df["volatility_pct"].notna()
        & (df["volatility_pct"] > threshold)
    )

    return df
