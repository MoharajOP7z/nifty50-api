import os
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()

app = FastAPI(
    title="Nifty50 1-Min OHLCV API",
    description="Private API — data stays local. 14 years of NSE Nifty 50 1-min OHLCV.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET"],
    allow_headers=["*"],
)

# ── Load Data ──
DATA_PATH = Path(os.getenv("DATA_PATH", "data/nifty50_1min_2011_2025_FULL.parquet"))
if not DATA_PATH.exists():
    raise FileNotFoundError(
        f"\n\n❌ Parquet not found at: {DATA_PATH}"
        "\n   Set DATA_PATH in your .env file\n"
    )
print(f"📂 Loading: {DATA_PATH}")
DF = pd.read_parquet(DATA_PATH)
if "datetime" in DF.columns:
    DF = DF.set_index("datetime")
elif "Datetime" in DF.columns:
    DF = DF.set_index("Datetime")
DF.index = pd.to_datetime(DF.index)
DF = DF.sort_index()
print(f"✅ {len(DF):,} rows | {DF.index.min().date()} → {DF.index.max().date()}")

FREQ_MAP = {"1min": "1min", "5min": "5min", "15min": "15min", "1h": "1h", "1d": "1D"}

def resample_ohlcv(df, freq):
    return df.resample(freq).agg(
        open=("open", "first"), high=("high", "max"),
        low=("low", "min"), close=("close", "last"), volume=("volume", "sum"),
    ).dropna(subset=["open"])

def get_slice(start, end):
    mask = (DF.index.date >= start) & (DF.index.date <= end)
    result = DF[mask]
    if len(result) == 0:
        raise HTTPException(404, detail=f"No data for {start} → {end}.")
    return result

@app.get("/")
def root():
    return {
        "api": "Nifty50 1-Min OHLCV API", "version": "1.0.0",
        "rows": len(DF), "range": f"{DF.index.min().date()} → {DF.index.max().date()}",
        "endpoints": ["/ohlc", "/features", "/expiry", "/health", "/docs"],
        "github": "https://github.com/MoharajOP7z/nifty50-api",
    }

@app.get("/ohlc")
def get_ohlc(start: date, end: date, freq: str = "1min"):
    if start > end: raise HTTPException(400, "start must be before end")
    result = get_slice(start, end)[["open","high","low","close","volume"]]
    if freq != "1min":
        result = resample_ohlcv(result, FREQ_MAP[freq])
    records = result.reset_index().rename(columns={"index":"datetime"}).to_dict(orient="records")
    return {"symbol":"NIFTY50","freq":freq,"rows":len(records),"data":records}

@app.get("/features")
def get_features(start: date, end: date, freq: str = "1min"):
    if start > end: raise HTTPException(400, "start must be before end")
    raw = get_slice(start, end)[["open","high","low","close","volume"]].copy()
    if freq != "1min":
        raw = resample_ohlcv(raw, FREQ_MAP[freq])
    r = raw.copy()
    r["returns"] = r["close"].pct_change()
    r["log_returns"] = np.log(r["close"] / r["close"].shift(1))
    r["sma_20"] = r["close"].rolling(20).mean()
    r["sma_50"] = r["close"].rolling(50).mean()
    ema12 = r["close"].ewm(span=12, adjust=False).mean()
    ema26 = r["close"].ewm(span=26, adjust=False).mean()
    r["macd"] = ema12 - ema26
    r["bb_mid"] = r["close"].rolling(20).mean()
    bb_std = r["close"].rolling(20).std()
    r["bb_upper"] = r["bb_mid"] + 2*bb_std
    r["bb_lower"] = r["bb_mid"] - 2*bb_std
    delta = r["close"].diff()
    gain = delta.clip(lower=0).rolling(14).mean()
    loss = (-delta.clip(upper=0)).rolling(14).mean()
    r["rsi_14"] = 100 - (100 / (1 + gain/loss))
    r["volatility_20"] = r["returns"].rolling(20).std()
    if r["volume"].sum() > 0:
        r["vwap"] = (r["close"] * r["volume"]).groupby(r.index.date).cumsum() / r["volume"].groupby(r.index.date).cumsum()
    records = r.dropna().reset_index().rename(columns={"index":"datetime"}).to_dict(orient="records")
    return {"symbol":"NIFTY50","freq":freq,"rows":len(records),
            "indicators":["sma_20","sma_50","macd","bb_upper","bb_lower","bb_mid","rsi_14","volatility_20"],
            "data":records}

@app.get("/expiry")
def get_expiry(year: int):
    if "monthly_expiry" not in DF.columns:
        raise HTTPException(404, "Expiry columns not in this parquet")
    sub = DF[DF.index.year == year]
    daily = sub[sub.index.time == pd.Timestamp("09:15").time()]
    monthly = sorted(daily[daily["is_monthly_expiry"]].index.date.tolist()) if "is_monthly_expiry" in daily.columns else []
    weekly = sorted(daily[daily["is_weekly_expiry"]].index.date.tolist()) if "is_weekly_expiry" in daily.columns else []
    return {"year":year, "monthly_expiries":[str(d) for d in monthly], "weekly_expiries":[str(d) for d in weekly]}

@app.get("/health")
def health():
    return {"status":"ok", "rows":len(DF), "from":str(DF.index.min().date()), "to":str(DF.index.max().date())}