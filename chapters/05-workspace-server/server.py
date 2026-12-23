# server.py
import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from db_tools_sqlite import Database, register_db_tools
from github_tools import register_github_tools
from slack_tools import register_slack_tools

from mcp.server import MCPServer

db = Database(os.environ.get("SQLITE_PATH", "test.db"))


@asynccontextmanager
async def lifespan(server: MCPServer) -> AsyncIterator[None]:
    await db.open()
    try:
        yield
    finally:
        await db.close()


mcp = MCPServer("workspace", lifespan=lifespan)
register_db_tools(mcp, db)
register_github_tools(mcp, os.environ.get("GITHUB_TOKEN", ""))
if os.environ.get("SLACK_BOT_TOKEN"):
    register_slack_tools(mcp, os.environ["SLACK_BOT_TOKEN"])

if __name__ == "__main__":
    mcp.run()
