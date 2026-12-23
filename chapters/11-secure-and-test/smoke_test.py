# smoke_test.py: python smoke_test.py https://my-server.example.com/mcp   (token in MCP_TOKEN)
import asyncio
import os
import sys

import httpx2

from mcp import Client
from mcp.client.streamable_http import streamable_http_client


async def smoke_test(url: str, token: str) -> str:
    """Return what went wrong, or an empty string."""
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    async with httpx2.AsyncClient(headers=headers, timeout=httpx2.Timeout(30.0, read=300.0)) as http:
        async with Client(streamable_http_client(url, http_client=http)) as client:
            tools = (await client.list_tools()).tools
            if not tools:
                return "no tools registered"
            checks = {
                "list_tables": {},
                "server_status": {},
                "query_database": {"query": {"sql": "SELECT 1 AS ok"}},
            }
            for name, arguments in checks.items():
                result = await client.call_tool(name, arguments)
                if result.is_error:
                    return f"{name}: {result.content[0].text}"
            print(f"Smoke test passed: {len(tools)} tools OK")
            return ""


if __name__ == "__main__":  # pytest also imports files named *_test.py
    problem = asyncio.run(smoke_test(sys.argv[1], os.environ.get("MCP_TOKEN", "")))
    if problem:
        sys.exit(f"Smoke test failed: {problem}")
