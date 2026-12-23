import asyncio

import anthropic
from llm_adapters import CLAUDE_MODEL, result_text

from mcp import Client, ConnectionClosedError, MCPError, RequestTimeoutError


async def safe_tool_call(client: Client, tool_name: str, arguments: dict) -> str:
    try:
        result = await client.call_tool(tool_name, arguments, read_timeout_seconds=30)
        return result_text(result)
    except RequestTimeoutError:
        return f"Tool '{tool_name}' timed out after 30 seconds"
    except ConnectionClosedError:
        return "Lost connection to MCP server"
    except MCPError as e:
        return f"Server error: {e}"
    except Exception as e:
        return f"Unexpected error calling '{tool_name}': {e}"


async def call_llm_with_retry(client, messages, tools, max_retries=3):
    for attempt in range(max_retries):
        try:
            return await client.messages.create(
                model=CLAUDE_MODEL,
                max_tokens=4096,
                tools=tools,
                messages=messages
            )
        except anthropic.RateLimitError:
            wait = 2 ** attempt
            await asyncio.sleep(wait)
        except anthropic.APIError as e:
            if attempt == max_retries - 1:
                raise
    raise Exception("LLM API failed after retries")
