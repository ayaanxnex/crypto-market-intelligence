# Viva cheat-sheet (Project 1: ETL + EDA)

**API:** CoinGecko `GET /api/v3/coins/markets`
- vs_currency=usd (price currency), order=market_cap_desc, per_page=50, page=1, sparkline=true, price_change_percentage=1h,24h,7d
- Status codes: 200 ok | 429 rate limit -> wait + retry | 5xx -> retry (3x) | 401/403/404 -> fail fast (`raise_for_status`)
- Key lives in `.env` (COINGECKO_API_KEY), read by pydantic-settings in `pipeline/config.py`. `.env` is in `.gitignore`, so it is never in the repo or code.

**Transform (pandas):** build DataFrame from validated coins, cast rank to Int64, serialise sparkline to JSON text, compute volatility_pct, liquidity_ratio (inf -> NaN, zero denominators masked), is_volatility_alert, drop duplicate ids. Rows: 50 in -> 50 valid -> 50 out (say your real numbers from the run).

**Validate (Pydantic):** `CryptoSchema` in `pipeline/validate.py`: Field(gt=0) price, Field(ge=0) volume/market cap, finite-number validator, high>=low model validator, duplicate ids rejected. Bad rows go to `rejected_records.csv`, pipeline never crashes. Show it live: `python viva_demo.py`.

**Load:** `df.to_csv(path, index=False)` -> `data/crypto_market_cleaned.csv`. index=False because the 0..49 pandas index is not data. File is OVERWRITTEN each run (not appended), and ids are de-duplicated, so a rerun adds no duplicate rows. Reload: `pd.read_csv(...)`.

**EDA:** run `python -m pipeline.eda_csv` -> plots in `eda_output/`. Prepare one question + one live pandas answer, e.g.
`df[df.is_volatility_alert][["name","volatility_pct"]]` or `df.groupby("is_volatility_alert").liquidity_ratio.mean()`.

Run order from a fresh terminal:
```
.\.venv\Scripts\Activate.ps1
pip install -r requirements-eda.txt
python -m pipeline.run_csv
python -m pipeline.eda_csv
python viva_demo.py
```
