# server.py (deployable version)
import logging
import os
import sys
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from auth import auth_options, load_tokens
from db_tools import Database, register_db_tools
from file_tools import register_file_tools
from github_tools import register_github_tools
from slack_tools import register_slack_tools
from starlette.requests import Request
from starlette.responses import JSONResponse
from tooling import setup_logging

from mcp.extensions.skills.server import Skills
from mcp.server import MCPServer
from mcp.server.transport_security import TransportSecuritySettings

setup_logging()
logger = logging.getLogger("mcp-server")

required_vars = ["DATABASE_URL", "GITHUB_TOKEN", "SLACK_BOT_TOKEN", "VALID_TOKENS", "PUBLIC_HOST"]
missing = [v for v in required_vars if not os.environ.get(v)]
if missing:
    logger.warning(f"Missing environment variables: {missing}")

USE_HTTP = os.environ.get("MCP_TRANSPORT", "stdio") == "http"
HOST = os.environ.get("HOST", "127.0.0.1")
PORT = int(os.environ.get("PORT", "8080"))
PUBLIC_HOST = os.environ.get("PUBLIC_HOST", "")  # for example my-server.up.railway.app
TOKENS = load_tokens()

if USE_HTTP and HOST not in ("127.0.0.1", "localhost") and not (TOKENS and PUBLIC_HOST):
    sys.exit("A public server needs VALID_TOKENS and PUBLIC_HOST. Set both, then start again.")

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


public_url = f"https://{PUBLIC_HOST}" if PUBLIC_HOST else f"http://127.0.0.1:{PORT}"
mcp = MCPServer(
    "workspace",
    lifespan=lifespan,
    extensions=[Skills(Path(__file__).parent / "skills")],
    **(auth_options(TOKENS, public_url) if TOKENS else {}),
)
register_db_tools(mcp, db)
register_github_tools(mcp, os.environ.get("GITHUB_TOKEN", ""))
if os.environ.get("SLACK_BOT_TOKEN"):
    register_slack_tools(mcp, os.environ["SLACK_BOT_TOKEN"])
register_file_tools(mcp)


@mcp.custom_route("/health", methods=["GET"])
async def health_check(request: Request) -> JSONResponse:
    """Open to everyone, so it says very little."""
    return JSONResponse({"status": "ok", "database": "up" if db.pool else "down"})


if __name__ == "__main__":
    if USE_HTTP:
        hosts = [f"127.0.0.1:{PORT}", f"localhost:{PORT}"]
        if PUBLIC_HOST:
            hosts += [PUBLIC_HOST, f"{PUBLIC_HOST}:*"]
        mcp.run(
            transport="streamable-http",
            host=HOST,
            port=PORT,
            stateless_http=True,
            transport_security=TransportSecuritySettings(allowed_hosts=hosts),
        )
    else:
        mcp.run()
