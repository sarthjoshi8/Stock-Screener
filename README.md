# 📈 Real-Time Stock Screener & Financial Dashboard

A full-stack financial analytics platform that aggregates live stock data, computes technical indicators, and delivers a Bloomberg-inspired dashboard with real-time WebSocket price feeds, screener filters, and portfolio tracking.

> Built by **Sarth Hemant Joshi** | VIT Vellore | [GitHub](https://github.com/SarthJoshi) | [LinkedIn](https://linkedin.com/in/sarthjoshi)

---

## 🏗️ Architecture

```
React Dashboard
     │
     ├── REST API (FastAPI)    ← Stock data, screener, portfolio
     └── WebSocket (FastAPI)   ← Live price tick stream

FastAPI Backend
     │
     ├── Alpha Vantage API     ← OHLCV price data
     ├── Yahoo Finance (yfinance) ← Fundamentals, financials
     ├── PostgreSQL            ← Watchlists, portfolios, alerts
     └── Redis                 ← Price cache, rate limit guard

Background Scheduler (APScheduler)
     └── Refreshes prices every 60s during market hours
```

---

## 🚀 Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.11, FastAPI |
| Data Sources | Alpha Vantage API, yfinance |
| Database | PostgreSQL (asyncpg) |
| Cache | Redis |
| Scheduler | APScheduler |
| Frontend | React.js 18, Redux Toolkit, TailwindCSS |
| Charts | Recharts, Lightweight Charts (TradingView) |
| Real-time | WebSocket (FastAPI native) |
| Deployment | Docker, Docker Compose |

---

## ✨ Features

- 📡 **Live price WebSocket** — real-time tick-by-tick price updates
- 🔍 **Advanced Screener** — filter by P/E ratio, market cap, RSI, volume, sector
- 📊 **Technical Indicators** — SMA, EMA, RSI, MACD, Bollinger Bands (computed in Python)
- 💼 **Portfolio Tracker** — add holdings, track P&L, unrealised gains
- 🔔 **Price Alerts** — set target price; notified via WebSocket push
- 🕯️ **Candlestick Charts** — TradingView Lightweight Charts integration
- 📰 **Market Overview** — indices (Nifty 50, Sensex, S&P 500) at a glance
- 📥 **Export** — download screener results as CSV

---

## 📁 Project Structure

```
StockScreener/
├── backend/
│   ├── app/
│   │   ├── main.py               # FastAPI app + WebSocket + lifespan
│   │   ├── routes/
│   │   │   ├── stocks.py         # /api/stocks — quote, history, search
│   │   │   ├── screener.py       # /api/screener — filter stocks
│   │   │   └── portfolio.py      # /api/portfolio — CRUD holdings
│   │   ├── services/
│   │   │   ├── market_data.py    # Alpha Vantage + yfinance fetcher
│   │   │   ├── indicators.py     # SMA, EMA, RSI, MACD, Bollinger
│   │   │   ├── screener.py       # Screener filter engine
│   │   │   └── scheduler.py      # APScheduler price refresh
│   │   ├── models/
│   │   │   ├── database.py       # asyncpg pool + migrations
│   │   │   └── schemas.py        # Pydantic request/response models
│   │   └── utils/
│   │       ├── cache.py          # Redis cache wrapper
│   │       └── helpers.py        # Market hours, formatting
│   ├── tests/
│   │   ├── test_indicators.py
│   │   └── test_screener.py
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── StockCard.jsx
│   │   │   ├── CandlestickChart.jsx
│   │   │   ├── ScreenerTable.jsx
│   │   │   ├── PortfolioSummary.jsx
│   │   │   └── LiveTicker.jsx
│   │   ├── pages/
│   │   │   ├── Dashboard.jsx
│   │   │   ├── Screener.jsx
│   │   │   └── Portfolio.jsx
│   │   ├── store/
│   │   │   ├── stocksSlice.js
│   │   │   └── portfolioSlice.js
│   │   ├── hooks/
│   │   │   ├── useLivePrice.js
│   │   │   └── useScreener.js
│   │   └── utils/
│   │       └── formatters.js
│   └── package.json
├── docker-compose.yml
└── README.md
```

---

## ⚙️ Quick Start

### Docker Compose
```bash
git clone https://github.com/SarthJoshi/stock-screener.git
cd stock-screener
cp backend/.env.example backend/.env
# Add your ALPHA_VANTAGE_API_KEY (free at alphavantage.co)
docker-compose up --build
# API  → http://localhost:8000
# Docs → http://localhost:8000/docs  (FastAPI Swagger UI)
# App  → http://localhost:3000
```

### Manual
```bash
cd backend
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload

cd ../frontend
npm install && npm start
```

---

## 🔌 API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/stocks/{symbol}` | Quote + technicals |
| `GET` | `/api/stocks/{symbol}/history` | OHLCV history |
| `GET` | `/api/stocks/search?q=` | Search by name/symbol |
| `POST`| `/api/screener/run` | Run screener with filters |
| `GET` | `/api/portfolio` | Get holdings |
| `POST`| `/api/portfolio/add` | Add holding |
| `WS`  | `/ws/prices` | Live price stream |

---

## 📊 Technical Indicators Implemented

| Indicator | Description |
|---|---|
| SMA / EMA | Simple & Exponential Moving Average (configurable period) |
| RSI | Relative Strength Index (14-period default) |
| MACD | Moving Average Convergence Divergence |
| Bollinger Bands | 20-period SMA ± 2 standard deviations |
| Volume SMA | Average volume comparison |

---

## 🧪 Tests
```bash
cd backend
pytest tests/ -v
pytest tests/ --cov=app --cov-report=html
```

---

## 📄 License
MIT — Sarth Hemant Joshi
