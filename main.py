# app/main.py — FastAPI application entry point
# Author: Sarth Hemant Joshi | github.com/SarthJoshi

from contextlib import asynccontextmanager
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
import asyncio
import json

from app.models.database  import init_db
from app.utils.cache      import init_cache, get_cached_price
from app.services.scheduler import start_scheduler
from app.routes           import stocks, screener, portfolio


# ── WebSocket Connection Manager ─────────────────────────────────────────────

class ConnectionManager:
    """Manages active WebSocket connections for live price broadcasting."""

    def __init__(self):
        self.active: dict[str, list[WebSocket]] = {}  # symbol → [ws1, ws2, ...]

    async def connect(self, websocket: WebSocket, symbol: str):
        await websocket.accept()
        self.active.setdefault(symbol.upper(), []).append(websocket)

    def disconnect(self, websocket: WebSocket, symbol: str):
        conns = self.active.get(symbol.upper(), [])
        if websocket in conns:
            conns.remove(websocket)

    async def broadcast(self, symbol: str, data: dict):
        dead = []
        for ws in self.active.get(symbol.upper(), []):
            try:
                await ws.send_text(json.dumps(data))
            except Exception:
                dead.append(ws)
        for ws in dead:
            self.disconnect(ws, symbol)


manager = ConnectionManager()


# ── App Lifespan (startup / shutdown) ────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Run setup before the app starts accepting requests."""
    await init_db()
    await init_cache()
    start_scheduler()
    print("[App] Startup complete — DB, Redis, Scheduler ready")
    yield
    print("[App] Shutting down")


# ── FastAPI App ───────────────────────────────────────────────────────────────

app = FastAPI(
    title="Stock Screener API",
    description="Real-time stock screening, technical indicators, portfolio tracking",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(stocks.router,    prefix="/api/stocks",    tags=["Stocks"])
app.include_router(screener.router,  prefix="/api/screener",  tags=["Screener"])
app.include_router(portfolio.router, prefix="/api/portfolio", tags=["Portfolio"])


# ── WebSocket — Live Price Stream ─────────────────────────────────────────────

@app.websocket("/ws/prices")
async def websocket_prices(websocket: WebSocket):
    """
    Connect with: ws://localhost:8000/ws/prices
    Send JSON: { "action": "subscribe", "symbol": "AAPL" }
    Receive:   { "symbol": "AAPL", "price": 182.35, "change": +0.42, "ts": "..." }
    """
    await websocket.accept()
    subscribed: set[str] = set()

    try:
        while True:
            raw = await asyncio.wait_for(websocket.receive_text(), timeout=30.0)
            msg = json.loads(raw)

            action = msg.get("action")
            symbol = msg.get("symbol", "").upper()

            if action == "subscribe" and symbol:
                subscribed.add(symbol)
                await manager.connect(websocket, symbol)
                # Send immediate cached price on subscribe
                cached = await get_cached_price(symbol)
                if cached:
                    await websocket.send_text(json.dumps({"symbol": symbol, **cached}))

            elif action == "unsubscribe" and symbol:
                subscribed.discard(symbol)
                manager.disconnect(websocket, symbol)

    except (WebSocketDisconnect, asyncio.TimeoutError):
        for sym in subscribed:
            manager.disconnect(websocket, sym)


# ── Health Check ──────────────────────────────────────────────────────────────

@app.get("/api/health", tags=["Health"])
async def health():
    return {"status": "ok", "version": "1.0.0"}
