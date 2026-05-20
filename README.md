# 📈 Nifty50 1-Min OHLCV API

![Python](https://img.shields.io/badge/Python-3.11-blue?style=flat-square&logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-0.111-green?style=flat-square&logo=fastapi)
![Poetry](https://img.shields.io/badge/Poetry-1.8-orange?style=flat-square&logo=poetry)
![Ruff](https://img.shields.io/badge/Ruff-lint-purple?style=flat-square)
![License](https://img.shields.io/badge/Code-MIT-yellow?style=flat-square)
![Data](https://img.shields.io/badge/Data-CC0_1.0-lightgrey?style=flat-square)

Private-first FastAPI serving **14 years of NSE Nifty 50 1-minute OHLCV data** (2011–2025)
with expiry calendar and computed technical indicators.

> Data infrastructure layer powering 5 quant finance portfolio projects.
> Raw data stays local — only the pipeline is open source.

---

## ⚡ Quick Start (local)

```bash
git clone https://github.com/MoharajOP7z/nifty50-api.git
cd nifty50-api

poetry install
cp .env.example .env
# edit .env → set DATA_PATH to your parquet file

make dev
# → http://localhost:8000/docs
```

---

## 🔗 Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API info and status |
| GET | `/ohlc` | OHLCV bars — any frequency |
| GET | `/features` | OHLCV + technical indicators |
| GET | `/expiry` | Expiry calendar by year |
| GET | `/health` | Health check |
| GET | `/docs` | Interactive Swagger UI |

### Parameters — `/ohlc` and `/features`

| Param | Type | Options | Required |
|---|---|---|---|
| `start` | date | `2020-01-01` | ✅ |
| `end` | date | `2020-12-31` | ✅ |
| `freq` | string | `1min` `5min` `15min` `1h` `1d` | optional |

### Example calls

```bash
# Daily bars for 2024
GET /ohlc?start=2024-01-01&end=2024-12-31&freq=1d

# 15-min bars with indicators
GET /features?start=2023-06-01&end=2023-12-31&freq=15min

# Expiry calendar for 2023
GET /expiry?year=2023
```

### Call from Python

```python
import requests
import pandas as pd

API = "http://localhost:8000"

def nifty(start, end, freq="1min", features=False):
    endpoint = "/features" if features else "/ohlc"
    r = requests.get(f"{API}{endpoint}",
                     params={"start": start, "end": end, "freq": freq})
    df = pd.DataFrame(r.json()["data"])
    df["datetime"] = pd.to_datetime(df["datetime"])
    return df.set_index("datetime")

# Usage
df = nifty("2023-01-01", "2023-12-31", freq="15min")
df = nifty("2023-01-01", "2023-12-31", features=True)
```

---

## 📦 Data

| Property | Value |
|---|---|
| Coverage | 2011-01-03 → 2025-12-31 |
| Rows | 1,387,067 |
| Frequency | 1-minute (09:15–15:29 IST) |
| OHLCV nulls | 0 |
| Format | Parquet (Snappy compressed) |

> **Data is not redistributed.** Raw OHLCV stays on your local machine.
> Collect your own data using `data/collector.py` or any broker API
> (Zerodha Kite, Upstox). See Kaggle dataset for schema reference.

**Kaggle (schema + expiry calendar) →**
https://kaggle.com/datasets/moharaj7z/nifty-50-intraday-min-ohlcv-expiry-20112025

### NSE Expiry Periods — correctly handled

```
Period 1  2011–2015   Monthly + Yearly long-dated
                      Raw data mislabels yearly as "weekly" — fixed
Period 2  2016–2018   Monthly only
Period 3  2019–2025   Monthly + Weekly (NSE introduced weekly Feb 2019)
```

---

## 🛠️ Stack

| Tool | Purpose |
|---|---|
| **FastAPI** | REST API framework |
| **Poetry** | Dependency management + virtual env |
| **Ruff** | Linter + formatter |
| **MyPy** | Static type checking |
| **pre-commit** | Auto-runs checks before every commit |
| **pytest** | Test suite |
| **Docker** | Containerisation (data mounted at runtime) |

---

## 🗂️ Project Structure

```
nifty50-api/
├── api/
│   └── main.py          # FastAPI app — 5 endpoints
├── data/
│   └── features.py      # Technical indicator engine
├── tests/
│   └── test_api.py      # pytest test suite
├── pyproject.toml       # Poetry + Ruff + MyPy config
├── Makefile             # Dev shortcuts
├── Dockerfile           # Data mounted at runtime, never baked in
├── .pre-commit-config.yaml
├── .env.example         # Copy to .env, set DATA_PATH
└── README.md
```

---

## 🚀 Makefile Commands

```bash
make install     # poetry install + pre-commit setup
make dev         # start API with hot reload
make lint        # ruff check
make format      # ruff fix + format
make typecheck   # mypy
make test        # pytest
make docker-build
make docker-run
make clean
```

---

## 📊 Used In

| # | Project | Stack |
|---|---|---|
| 01 | [Momentum Strategy Backtester](#) | Python · Pandas · Sharpe Ratio |
| 02 | [Market Data Dashboard](#) | Plotly · FastAPI · Anomaly Detection |
| 03 | [ML Return Predictor](#) | XGBoost · LightGBM · Feature Engineering |
| 04 | [ESG Sentiment Analyser](#) | NLTK · Web Scraping · NLP |
| 05 | [Financial Report Automator](#) | Pandas · PDF Generation |

---

## ⚠️ Data Notice

This API reads data from your local machine only.
Raw NSE Nifty 50 data is owned by NSE Data & Analytics Limited.
This project does not redistribute market data.
For personal research and portfolio use only.

---

## 📄 License

Code: **MIT** | Data: **CC0 1.0** (expiry calendar only)