# db_tools.py
import asyncpg
from pydantic import BaseModel, Field, field_validator
from tooling import handle_errors, log_tool_call

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError


class Database:
    """Holds the connection pool. The server opens it at startup and closes it at shutdown."""

    def __init__(self, url: str):
        self.url = url
        self.pool: asyncpg.Pool | None = None

    async def open(self) -> None:
        self.pool = await asyncpg.create_pool(
            self.url,
            min_size=2,  # Keep 2 connections warm
            max_size=10,  # Never exceed 10 connections
            command_timeout=30,  # Kill queries after 30 seconds
            max_inactive_connection_lifetime=300,  # Recycle idle connections
        )

    async def close(self) -> None:
        if self.pool:
            await self.pool.close()

    async def fetch(self, sql: str) -> list[asyncpg.Record]:
        """Run one statement inside a transaction that cannot write."""
        if self.pool is None:
            raise ToolError("The database is not available.")
        try:
            async with self.pool.acquire() as conn, conn.transaction(readonly=True):
                return await conn.fetch(sql)
        except asyncpg.PostgresError as e:
            raise ToolError(f"Database rejected the query: {e}") from e
        except TimeoutError as e:
            raise ToolError("The query ran longer than 30 seconds. Ask for less data.") from e


class DatabaseQuery(BaseModel):
    sql: str = Field(description="One SQL SELECT statement")
    max_rows: int = Field(default=100, ge=1, le=1000)

    @field_validator("sql")
    @classmethod
    def validate_sql(cls, value: str) -> str:
        value = value.strip().rstrip(";")
        if not value.upper().startswith(("SELECT", "WITH")):
            raise ValueError("Only SELECT queries are allowed")
        return value


def register_db_tools(mcp: MCPServer, db: Database) -> None:
    """Register database tools with the MCP server."""

    @mcp.tool()
    @log_tool_call
    @handle_errors
    async def query_database(query: DatabaseQuery) -> str:
        """Run a read-only SQL query against the database. Returns at most 1000 rows."""
        rows = await db.fetch(f"SELECT * FROM (\n{query.sql}\n) AS q LIMIT {query.max_rows}")
        if not rows:
            return "No results found."
        lines = [" | ".join(rows[0].keys())]
        lines.append("-" * len(lines[0]))
        lines.extend(" | ".join(str(v) for v in row.values()) for row in rows)
        return "\n".join(lines)

    @mcp.tool()
    @log_tool_call
    @handle_errors
    async def list_tables() -> str:
        """List all tables in the database with their row counts."""
        tables = await db.fetch("""
            SELECT tablename, quote_ident(tablename) AS safe_name
            FROM pg_tables
            WHERE schemaname = 'public'
            ORDER BY tablename
        """)
        results = []
        for table in tables:
            rows = await db.fetch(f"SELECT COUNT(*) AS n FROM {table['safe_name']}")
            results.append(f"{table['tablename']}: {rows[0]['n']} rows")
        return "\n".join(results)

    @mcp.resource("db://schema")
    async def get_schema() -> str:
        """Get the database schema for all public tables."""
        rows = await db.fetch("""
            SELECT table_name, column_name, data_type
            FROM information_schema.columns
            WHERE table_schema = 'public'
            ORDER BY table_name, ordinal_position
        """)
        lines, current_table = [], None
        for row in rows:
            if row["table_name"] != current_table:
                current_table = row["table_name"]
                lines.append(f"\n{current_table}:")
            lines.append(f"  {row['column_name']} ({row['data_type']})")
        return "\n".join(lines)
