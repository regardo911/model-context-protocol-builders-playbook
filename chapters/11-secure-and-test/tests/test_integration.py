# tests/test_integration.py: starts the real server as a program and talks to it like a client does
import os
import sys
from pathlib import Path

import pytest

from mcp import Client, StdioServerParameters

SERVER = Path(__file__).parent.parent / "server.py"  # one folder up from tests/


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.mark.anyio
@pytest.mark.skipif("DATABASE_URL" not in os.environ, reason="set DATABASE_URL to a test database")
async def test_server_integration():
    server = StdioServerParameters(
        command=sys.executable,
        args=[str(SERVER)],
        env={"DATABASE_URL": os.environ["DATABASE_URL"], "LOG_FILE": ""},
    )
    async with Client(server) as client:
        names = [tool.name for tool in (await client.list_tools()).tools]
        assert "query_database" in names
        assert "list_tables" in names

        result = await client.call_tool("list_tables")
        assert not result.is_error, result.content[0].text
        assert result.content[0].text
