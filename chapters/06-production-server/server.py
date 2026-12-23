# server.py (production version)
import logging
import os
import time
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from db_tools import Database, register_db_tools
from github_tools import register_github_tools
from slack_tools import register_slack_tools
from starlette.requests import Request
from starlette.responses import JSONResponse
from tooling import setup_logging

from mcp.server import MCPServer

setup_logging()
logger = logging.getLogger("mcp-server")
started = time.monotonic()
db = Database(os.environ.get("DATABASE_URL", "postgresql://localhost/mydb"))


@asynccontextmanager
async def lifespan(server: MCPServer) -> AsyncIterator[None]:
    try:
        await db.open()
        logger.info("Database connected")
    except Exception as e:  # keep the other tools alive
        logger.warning("Database unavailable: %s. Database tools will return an error.", e)
    try:
        yield
    finally:
        await db.close()
        logger.info("Server stopped, connections closed")


mcp = MCPServer("workspace", lifespan=lifespan)
register_db_tools(mcp, db)
register_github_tools(mcp, os.environ.get("GITHUB_TOKEN", ""))
if os.environ.get("SLACK_BOT_TOKEN"):
    register_slack_tools(mcp, os.environ["SLACK_BOT_TOKEN"])


@mcp.custom_route("/health", methods=["GET"])
async def health_check(request: Request) -> JSONResponse:
    return JSONResponse(
        {
            "status": "healthy",
            "database": "up" if db.pool else "down",
            "uptime_seconds": round(time.monotonic() - started),
            "tools_registered": len(await mcp.list_tools()),
        }
    )


if __name__ == "__main__":
    if os.environ.get("MCP_TRANSPORT", "stdio") == "http":
        mcp.run(
            transport="streamable-http",
            host=os.environ.get("HOST", "127.0.0.1"),
            port=int(os.environ.get("PORT", "8080")),
        )
    else:
        mcp.run()
