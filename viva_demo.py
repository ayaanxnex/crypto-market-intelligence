"""Viva helper: shows Pydantic rejecting bad records. Run: python viva_demo.py
Works offline (no API call needed)."""
from pipeline.validate import validate_markets

good_row = dict(id="bitcoin", symbol="btc", name="Bitcoin", current_price=60000,
                high_24h=61000, low_24h=59000, total_volume=1e9, market_cap=1e12)

bad_rows = [
    {**good_row, "id": "fakecoin1", "current_price": -5},           # gt=0 broken
    {**good_row, "id": "fakecoin2", "high_24h": 10, "low_24h": 50}, # high < low
    {**good_row, "id": "fakecoin3", "market_cap": "abc"},           # not a number
    {k: v for k, v in good_row.items() if k != "name"},             # missing name
    good_row,                                                       # duplicate of good
]

good, rejected = validate_markets([good_row] + bad_rows)
print(f"Input: {1 + len(bad_rows)} | Accepted: {len(good)} | Rejected: {len(rejected)}")
for r in rejected:
    print(" REJECTED ->", r)
