# ask.py: one question, one answer
import asyncio
import sys

from client import SERVER
from llm_adapters import ask_with_claude as ask

from mcp import Client


async def main() -> None:
    async with Client(SERVER) as client:
        print(await ask(client, sys.argv[1]))


asyncio.run(main())
