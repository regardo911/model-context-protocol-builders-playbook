# tests/test_db_tools.py: fast tests, no network and no real database
import pytest
from db_tools import register_db_tools

from mcp import Client
from mcp.server import MCPServer


class FakeDatabase:
    """Stands in for Database. Returns canned rows and records the SQL it was given."""

    def __init__(self):
        self.seen: list[str] = []

    async def fetch(self, sql: str):
        self.seen.append(sql)
        if "pg_tables" in sql:
            return [{"tablename": "users", "safe_name": "users"}, {"tablename": "orders", "safe_name": "orders"}]
        return [{"n": 100}]


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture
def db():
    return FakeDatabase()


@pytest.fixture
async def client(db):
    mcp = MCPServer("test")
    register_db_tools(mcp, db)
    async with Client(mcp, raise_exceptions=True) as c:
        yield c


@pytest.mark.anyio
async def test_query_rejects_non_select(client, db):
    result = await client.call_tool("query_database", {"query": {"sql": "DROP TABLE users"}})
    assert result.is_error
    assert "Only SELECT queries are allowed" in result.content[0].text
    assert db.seen == []  # nothing reached the database


@pytest.mark.anyio
async def test_list_tables_returns_data(client):
    result = await client.call_tool("list_tables")
    assert not result.is_error
    assert result.content[0].text == "users: 100 rows\norders: 100 rows"
