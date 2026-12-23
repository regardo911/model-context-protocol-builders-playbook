# db_tools_sqlite.py
import sqlite3
from pathlib import Path

import aiosqlite

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError


class Database:
    def __init__(self, path: str):
        self.uri = f"{Path(path).resolve().as_uri()}?mode=ro"

    async def open(self) -> None:
        await self.fetch("SELECT 1")

    async def close(self) -> None:
        pass

    async def fetch(self, sql: str) -> list[sqlite3.Row]:
        try:
            async with aiosqlite.connect(self.uri, uri=True) as conn:
                conn.row_factory = sqlite3.Row
                return list(await conn.execute_fetchall(sql))
        except sqlite3.Error as e:
            raise ToolError(f"Database rejected the query: {e}") from e


def register_db_tools(mcp: MCPServer, db: Database) -> None:
    @mcp.tool()
    async def query_database(sql: str) -> str:
        """Run a read-only SQL query. Only SELECT queries are allowed."""
        if not sql.strip().upper().startswith("SELECT"):
            raise ToolError("Only SELECT queries are allowed.")
        rows = await db.fetch(sql)
        if not rows:
            return "No results found."
        lines = [" | ".join(rows[0].keys())]
        lines.append("-" * len(lines[0]))
        lines.extend(" | ".join(str(v) for v in row) for row in rows)
        return "\n".join(lines)

    @mcp.tool()
    async def list_tables() -> str:
        """List all tables in the database with their row counts."""
        tables = await db.fetch(
            "SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
        )
        results = []
        for table in tables:
            safe_name = '"' + table["name"].replace('"', '""') + '"'
            rows = await db.fetch(f"SELECT COUNT(*) AS n FROM {safe_name}")
            results.append(f"{table['name']}: {rows[0]['n']} rows")
        return "\n".join(results)

    @mcp.resource("db://schema")
    async def get_schema() -> str:
        """Get the CREATE statement for every table."""
        rows = await db.fetch("SELECT sql FROM sqlite_master WHERE type = 'table' AND sql IS NOT NULL ORDER BY name")
        return "\n\n".join(row["sql"] for row in rows)
