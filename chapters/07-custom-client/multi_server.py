# multi_server.py: one client program, several servers
import asyncio
import sys

from client import SERVER

from mcp import Client, StdioServerParameters


async def main(weather_server: str) -> None:
    async with (
        Client(SERVER) as database,
        Client(StdioServerParameters(command=sys.executable, args=[weather_server])) as weather,
    ):
        # Map each tool name to the server that owns it.
        routes: dict[str, Client] = {}
        for name, client in {"database": database, "weather": weather}.items():
            for tool in (await client.list_tools()).tools:
                if tool.name in routes:
                    raise ValueError(f"Two servers offer a tool named {tool.name!r}")
                routes[tool.name] = client
                print(f"{tool.name} -> {name}")

        async def call_tool(tool_name: str, arguments: dict):
            return await routes[tool_name].call_tool(tool_name, arguments)

        print((await call_tool("get_weather", {"city": "Oslo"})).content[0].text)
        print((await call_tool("list_tables", {})).content[0].text)


asyncio.run(main(sys.argv[1]))
