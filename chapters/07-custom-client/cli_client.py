# cli_client.py: chat with your server through Claude, no Claude Desktop needed
import asyncio
import os

from client import SERVER
from llm_adapters import ask_with_claude

from mcp import Client


async def main() -> None:
    # Set MCP_URL to use a server that runs over HTTP. Leave it unset to start one locally.
    async with Client(os.environ.get("MCP_URL") or SERVER) as client:
        tools = (await client.list_tools()).tools
        print(f"Connected. {len(tools)} tools available.\nType 'quit' to exit.\n")
        history: list = []
        while True:
            question = await asyncio.to_thread(input, "You: ")
            if question.lower() in ("quit", "exit"):
                break
            print(f"\nAssistant: {await ask_with_claude(client, question, history)}\n")


if __name__ == "__main__":
    asyncio.run(main())
