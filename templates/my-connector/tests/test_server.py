# calls each tool in memory, like the Chapter 11 tests.
# a test fails as soon as you build its tool. write down what the tool should answer instead
import pytest
from server import mcp

from mcp import Client


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture
async def client():
    async with Client(mcp, raise_exceptions=True) as c:
        yield c


@pytest.mark.anyio
async def test_get_items(client):
    result = await client.call_tool("get_items", {"query": "open"})
    assert result.content[0].text == "Not built yet"


@pytest.mark.anyio
async def test_create_item(client):
    result = await client.call_tool("create_item", {"name": "First", "description": "A test item"})
    assert result.content[0].text == "Not built yet"


@pytest.mark.anyio
async def test_get_status(client):
    result = await client.call_tool("get_status")
    assert result.content[0].text == "Not built yet"
