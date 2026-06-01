# routes/portfolio.py — Portfolio CRUD endpoints
# Author: Sarth Hemant Joshi | github.com/SarthJoshi

from fastapi import APIRouter, HTTPException
from app.models.database  import get_pool
from app.models.schemas   import PortfolioHolding
from app.services.market_data import get_quote

router = APIRouter()


@router.get("/")
async def get_portfolio():
    """Get all holdings with current P&L."""
    pool = await get_pool()
    async with pool.acquire() as conn:
        rows = await conn.fetch(
            "SELECT * FROM portfolio WHERE user_id = 'default' ORDER BY created_at DESC"
        )

    holdings = []
    for row in rows:
        d = dict(row)
        try:
            q = await get_quote(d["symbol"])
            current_price = q.get("price", 0)
            cost          = float(d["buy_price"]) * float(d["qty"])
            current_val   = current_price * float(d["qty"])
            pnl           = current_val - cost
            pnl_pct       = (pnl / cost * 100) if cost else 0
            d.update({
                "current_price": current_price,
                "current_value": round(current_val, 2),
                "pnl":           round(pnl, 2),
                "pnl_pct":       round(pnl_pct, 2),
            })
        except Exception:
            d.update({"current_price": None, "current_value": None, "pnl": None, "pnl_pct": None})
        holdings.append(d)

    total_invested = sum(float(h["buy_price"]) * float(h["qty"]) for h in holdings)
    total_current  = sum(h["current_value"] or 0 for h in holdings)
    total_pnl      = total_current - total_invested

    return {
        "holdings":       holdings,
        "summary": {
            "total_invested": round(total_invested, 2),
            "total_current":  round(total_current, 2),
            "total_pnl":      round(total_pnl, 2),
            "total_pnl_pct":  round((total_pnl / total_invested * 100) if total_invested else 0, 2),
        }
    }


@router.post("/add", status_code=201)
async def add_holding(holding: PortfolioHolding):
    """Add a new holding to portfolio."""
    pool = await get_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            """INSERT INTO portfolio (symbol, qty, buy_price, buy_date, notes)
               VALUES ($1, $2, $3, $4, $5) RETURNING *""",
            holding.symbol.upper(), holding.qty, holding.buy_price,
            holding.buy_date, holding.notes
        )
    return dict(row)


@router.delete("/{holding_id}")
async def delete_holding(holding_id: int):
    """Remove a holding from portfolio."""
    pool = await get_pool()
    async with pool.acquire() as conn:
        result = await conn.execute(
            "DELETE FROM portfolio WHERE id = $1 AND user_id = 'default'", holding_id
        )
    if result == "DELETE 0":
        raise HTTPException(status_code=404, detail="Holding not found")
    return {"message": "Holding removed"}


@router.get("/performance")
async def get_performance():
    """Get portfolio performance breakdown by symbol."""
    pool = await get_pool()
    async with pool.acquire() as conn:
        rows = await conn.fetch("SELECT * FROM portfolio WHERE user_id = 'default'")

    performance = []
    for row in rows:
        d = dict(row)
        try:
            q = await get_quote(d["symbol"])
            cost        = float(d["buy_price"]) * float(d["qty"])
            current_val = q.get("price", 0) * float(d["qty"])
            pnl         = current_val - cost
            performance.append({
                "symbol":        d["symbol"],
                "qty":           float(d["qty"]),
                "buy_price":     float(d["buy_price"]),
                "current_price": q.get("price"),
                "cost_basis":    round(cost, 2),
                "current_value": round(current_val, 2),
                "pnl":           round(pnl, 2),
                "pnl_pct":       round((pnl / cost * 100) if cost else 0, 2),
                "weight_pct":    None,  # filled below
            })
        except Exception:
            pass

    total = sum(p["current_value"] for p in performance)
    for p in performance:
        p["weight_pct"] = round((p["current_value"] / total * 100) if total else 0, 2)

    return {"performance": performance, "total_value": round(total, 2)}
