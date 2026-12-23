# data_server.py
import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import datetime

import asyncpg
from pydantic import BaseModel

from mcp.server import MCPServer

pool: asyncpg.Pool | None = None


@asynccontextmanager
async def lifespan(server: MCPServer) -> AsyncIterator[None]:
    global pool
    pool = await asyncpg.create_pool(os.environ["DATABASE_URL"], min_size=1, max_size=5)
    try:
        yield
    finally:
        await pool.close()


mcp = MCPServer("data-server", lifespan=lifespan)


class Customer(BaseModel):
    name: str
    email: str
    company: str | None
    signed_up: datetime


class SignupStats(BaseModel):
    total: int
    business_emails: int
    consumer_emails: int


@mcp.tool()
async def get_recent_customers(hours: int = 24, after: datetime | None = None) -> list[Customer]:
    """Get customers who signed up in the last N hours, newest first.
    after: get everyone who signed up after this time instead."""
    rows = await pool.fetch(
        """
        SELECT name, email, company, created_at AS signed_up
        FROM customers
        WHERE created_at > COALESCE($2::timestamptz, NOW() - make_interval(hours => $1))
        ORDER BY created_at DESC
        """,
        hours,
        after,
    )
    return [Customer(**dict(row)) for row in rows]


@mcp.tool()
async def get_customer_stats(hours: int = 24) -> SignupStats:
    """Get summary statistics for recent signups."""
    row = await pool.fetchrow(
        """
        SELECT COUNT(*) AS total,
               COUNT(*) FILTER (WHERE email ~* '@(gmail|yahoo|hotmail)[.]com$') AS consumer
        FROM customers
        WHERE created_at > NOW() - make_interval(hours => $1)
        """,
        hours,
    )
    return SignupStats(
        total=row["total"], business_emails=row["total"] - row["consumer"], consumer_emails=row["consumer"]
    )


if __name__ == "__main__":
    mcp.run()
