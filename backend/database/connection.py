import os
import asyncpg
from typing import Optional

DATABASE_URL = os.getenv(
    "DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/checkmate"
)

_pool: Optional[asyncpg.Pool] = None


async def get_pool() -> asyncpg.Pool:
    global _pool
    if _pool is None:
        _pool = await asyncpg.create_pool(
            host="localhost",
            port=5432,
            user="postgres",
            password="postgres",
            database="checkmate",
            min_size=2,
            max_size=10,
        )
    return _pool


async def close_pool():
    global _pool
    if _pool is not None:
        await _pool.close()
        _pool = None


async def init_database():
    pool = await get_pool()
    schema_path = os.path.join(
        os.path.dirname(__file__), "..", "..", "sql", "schema.sql"
    )
    with open(schema_path, "r") as f:
        schema = f.read()
    async with pool.acquire() as conn:
        await conn.execute(schema)
