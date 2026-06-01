# models/database.py — PostgreSQL async pool + schema migration
# Author: Sarth Hemant Joshi | github.com/SarthJoshi

import os
import asyncpg

_pool = None


async def init_db():
    """Initialize the asyncpg connection pool and create tables."""
    global _pool
    _pool = await asyncpg.create_pool(
        dsn      = os.getenv("DATABASE_URL"),
        min_size = 2,
        max_size = 10,
    )
    await _migrate()
    print("[DB] Connected and migrated")


async def get_pool():
    return _pool


async def _migrate():
    async with _pool.acquire() as conn:
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS portfolio (
                id          SERIAL PRIMARY KEY,
                user_id     VARCHAR(100) DEFAULT 'default',
                symbol      VARCHAR(20)  NOT NULL,
                qty         NUMERIC      NOT NULL,
                buy_price   NUMERIC      NOT NULL,
                buy_date    TIMESTAMPTZ  DEFAULT NOW(),
                notes       TEXT,
                created_at  TIMESTAMPTZ  DEFAULT NOW()
            );

            CREATE TABLE IF NOT EXISTS watchlist (
                id       SERIAL PRIMARY KEY,
                user_id  VARCHAR(100) DEFAULT 'default',
                symbol   VARCHAR(20)  NOT NULL,
                added_at TIMESTAMPTZ  DEFAULT NOW(),
                UNIQUE (user_id, symbol)
            );

            CREATE TABLE IF NOT EXISTS alerts (
                id           SERIAL PRIMARY KEY,
                user_id      VARCHAR(100) DEFAULT 'default',
                symbol       VARCHAR(20)  NOT NULL,
                target_price NUMERIC      NOT NULL,
                direction    VARCHAR(10)  NOT NULL,
                triggered    BOOLEAN      DEFAULT FALSE,
                created_at   TIMESTAMPTZ  DEFAULT NOW()
            );
        """)
