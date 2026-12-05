# BlackCoin - Cryptocurrency Market Intelligence

**UET Lahore | P4AI Semester Project**

An automated, zero-cost ETL and Exploratory Data Analysis (EDA) pipeline that retrieves cryptocurrency market data from CoinGecko, validates and transforms the data, saves local CSV snapshots, and displays live market insights through a web dashboard.

## Technology Stack

- Python
- Requests - API data extraction
- Pydantic - data validation
- Pydantic Settings - configuration management
- Pandas - data cleaning and transformation
- CSV - local dataset storage
- Matplotlib and Seaborn - exploratory data analysis
- Chart.js - dashboard visualizations
- Vercel - web application deployment

## Project Architecture

1. **Extract:** Retrieve the top 50 cryptocurrencies from the CoinGecko API.
2. **Validate:** Validate incoming records using Pydantic.
3. **Transform:** Clean data and calculate volatility, liquidity ratios, and alert indicators using Pandas.
4. **Load:** Save the cleaned dataset as a local CSV snapshot.
5. **EDA:** Analyze market returns, volatility, correlations, market concentration, stablecoins, and outliers.
6. **Dashboard:** Display live cryptocurrency market information and visualizations.

## Run Locally

Python 3.12 or later is recommended.

Create and activate a virtual environment:

```powershell
python -m venv .venv
.venv\Scripts\activate
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

Run the ETL pipeline:

```powershell
python -m pipeline.run
```

Run exploratory data analysis:

```powershell
python -m pipeline.eda_csv
```

EDA charts and reports are generated in the `eda_output/` directory.

The cleaned dataset is saved in:

`data/crypto_market_cleaned.csv`

## Run the Web Application Locally

Install Vercel CLI:

```powershell
npm install -g vercel
```

Start the development server:

```powershell
vercel dev
```

## Environment Variables

Configure the following variables in your local `.env` file and Vercel project settings:

- `COINGECKO_API_KEY` - optional CoinGecko API key.
- `VOLATILITY_THRESHOLD` - volatility alert threshold; default is 10.
- `REFRESH_TOKEN` - secret used to authenticate manual pipeline refresh requests.

Never commit `.env` or expose secret values.

No database connection or `DATABASE_URL` is required.

## Deployment

1. Push the project to GitHub.
2. Import the repository into Vercel.
3. Configure the environment variables listed above.
4. Deploy the application.
5. Open the deployed dashboard and test the market data and refresh functionality.

The deployed dashboard fetches live data directly from CoinGecko. Local ETL snapshots and EDA reports are stored as CSV files in the project directory.

Persistent run history is not enabled in the database-free deployment.

## API Endpoints

- `GET /api/market` - retrieve and process live market data.
- `POST /api/refresh` - authenticate and execute a live pipeline refresh.
- `GET /api/health` - check API health and configuration.
- `GET /api/history` - retrieve cryptocurrency price history.
- `GET /api/runs` - report the availability of persistent run history.

## Important Notes

- CoinGecko public API usage is subject to rate limits.
- Missing cryptocurrency supply values are not automatically replaced with zero.
- Volatility alerts are calculated using the configured threshold.
- Vercel serverless storage is not used as persistent CSV storage.
- The project uses CSV for local ETL and EDA, and live API requests for deployed dashboard data.

---

**BlackCoin - One pipeline. Fifty assets. Clearer market signals.**

