# llm_adapters.py: one MCP client, three interchangeable models
import json
import os

import anthropic
from openai import OpenAI

from mcp import Client
from mcp.types import CallToolResult, TextContent

CLAUDE_MODEL = os.environ.get("CLAUDE_MODEL", "claude-sonnet-5-6")
OPENAI_MODEL = os.environ.get("OPENAI_MODEL", "gpt-6-luna")
LOCAL_MODEL = os.environ.get("LOCAL_MODEL", "qwen3.5:9b")


def result_text(result: CallToolResult) -> str:
    """Join every text block. A tool may return several blocks, or none."""
    text = "\n".join(block.text for block in result.content if isinstance(block, TextContent))
    return text or "(the tool returned no text)"


async def ask_with_claude(mcp: Client, question: str, history: list | None = None) -> str:
    claude_tools = [
        {"name": t.name, "description": t.description or "", "input_schema": t.input_schema}
        for t in (await mcp.list_tools()).tools
    ]
    client = anthropic.AsyncAnthropic()
    messages = history if history is not None else []
    messages.append({"role": "user", "content": question})

    while True:
        response = await client.messages.create(
            model=CLAUDE_MODEL, max_tokens=8192, tools=claude_tools, messages=messages
        )
        messages.append({"role": "assistant", "content": response.content})
        if response.stop_reason != "tool_use":
            return "".join(block.text for block in response.content if block.type == "text")

        # Claude can ask for several tools in one reply. Answer every one of them.
        results = []
        for block in response.content:
            if block.type != "tool_use":
                continue
            print(f"  [calling {block.name}...]")
            result = await mcp.call_tool(block.name, block.input, read_timeout_seconds=60)
            results.append(
                {
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": result_text(result),
                    "is_error": result.is_error,
                }
            )
        messages.append({"role": "user", "content": results})


async def ask_with_openai(
    mcp: Client, question: str, model: str = OPENAI_MODEL, base_url: str | None = None, api_key: str | None = None
) -> str:
    openai_tools = [
        {
            "type": "function",
            "function": {"name": t.name, "description": t.description or "", "parameters": t.input_schema},
        }
        for t in (await mcp.list_tools()).tools
    ]
    client = OpenAI(base_url=base_url, api_key=api_key)
    messages = [{"role": "user", "content": question}]

    while True:
        response = client.chat.completions.create(model=model, messages=messages, tools=openai_tools)
        message = response.choices[0].message
        if not message.tool_calls:
            return message.content or ""
        messages.append(message)
        for tool_call in message.tool_calls:
            print(f"  [calling {tool_call.function.name}...]")
            result = await mcp.call_tool(tool_call.function.name, json.loads(tool_call.function.arguments))
            messages.append({"role": "tool", "tool_call_id": tool_call.id, "content": result_text(result)})


async def ask_with_local_llm(mcp: Client, question: str) -> str:
    """Ollama speaks the OpenAI format on port 11434, so the OpenAI adapter works unchanged."""
    return await ask_with_openai(
        mcp, question, model=LOCAL_MODEL, base_url=os.environ.get("LOCAL_LLM_URL", "http://localhost:11434/v1"), api_key="ollama"
    )
