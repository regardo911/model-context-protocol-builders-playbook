# client.py: connect to a server, list its tools, call one
import asyncio
import os
import sys

from mcp import Client, StdioServerParameters

SERVER = StdioServerParameters(
    command=sys.executable,  # the same Python, so the server finds the same packages
    args=[os.environ.get("MCP_SERVER", "/absolute/path/to/production-server/server.py")],
    env={"DATABASE_URL": os.environ.get("DATABASE_URL", "postgresql://localhost/mydb")},
)


async def main() -> None:
    async with Client(SERVER) as client:
        print(f"Connected with MCP version {client.protocol_version}")
        for tool in (await client.list_tools()).tools:
            print(f"  {tool.name}: {tool.description}")
        result = await client.call_tool("list_tables")
        print(f"\nDatabase tables:\n{result.content[0].text}")


if __name__ == "__main__":
    asyncio.run(main())
