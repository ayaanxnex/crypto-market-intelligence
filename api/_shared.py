
import json
import logging
import time
from datetime import datetime, timezone

import pandas as pd

from pipeline.extract import extract_markets
from pipeline.validate import validate_markets
from pipeline.transform import transform_markets

logger = logging.getLogger(__name__)


def refresh():
    started = time.time()

    # 1. Extract
    raw = extract_markets(50)

    # 2. Validate
    valid, rejected = validate_markets(raw)

    # 3. Transform
    df = transform_markets(valid)

    # Remove duplicate IDs as an additional safety check
    if not df.empty:
        df = df.drop_duplicates(subset=["id"], keep="last")

    # 4. Generate volatility alerts
    alerts = []

    if not df.empty:
        alerts = df.loc[
            df["is_volatility_alert"],
            ["id", "symbol", "name", "volatility_pct"]
        ].to_dict("records")

    # 5. Build a JSON-ready snapshot
    timestamp = datetime.now(timezone.utc).isoformat()

    if df.empty:
        coins = []
    else:
        df = df.copy()
        df["timestamp"] = timestamp

        # Convert missing pandas values to JSON null
        df = df.astype(object).where(pd.notna(df), None)
        coins = df.to_dict("records")

        # Convert sparkline JSON text back into an array
        for coin in coins:
            sparkline = coin.get("sparkline_in_7d")

            if isinstance(sparkline, str):
                try:
                    coin["sparkline_in_7d"] = json.loads(sparkline)
                except ValueError:
                    coin["sparkline_in_7d"] = None

    snapshot = {
        "coins": coins,
        "count": len(coins),
        "timestamp": timestamp
    }

    duration_ms = int((time.time() - started) * 1000)

    return {
        "fetched": len(raw),
        "valid": len(valid),
        "rejected": len(rejected),
        "processed": len(coins),
        "rejections": rejected[:50],
        "alerts": alerts,
        "duration_ms": duration_ms,
        "total_market_cap": (
            float(df["market_cap"].sum())
            if not df.empty else 0.0
        ),
        "total_volume": (
            float(df["total_volume"].sum())
            if not df.empty else 0.0
        ),
        "status": "success",
        "source": "coingecko",
        "snapshot": snapshot
    }
