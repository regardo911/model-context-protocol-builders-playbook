# slack_tools.py
import os

import httpx2
from tooling import handle_errors, log_tool_call

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

SLACK_API = os.environ.get("SLACK_API_URL", "https://slack.com/api")


def register_slack_tools(mcp: MCPServer, bot_token: str) -> None:
    """Register Slack tools with the MCP server."""

    async def call(method: str, name: str, **kwargs) -> dict:
        async with httpx2.AsyncClient(headers={"Authorization": f"Bearer {bot_token}"}, timeout=20) as client:
            data = (await client.request(method, f"{SLACK_API}/{name}", **kwargs)).json()
        if not data.get("ok"):
            raise ToolError(f"Slack answered: {data.get('error', 'unknown error')}")
        return data

    @mcp.tool()
    @log_tool_call
    @handle_errors
    async def send_slack_message(channel: str, text: str) -> str:
        """Send a message to a Slack channel.
        channel: channel ID (e.g., 'C0123456789')"""
        await call("POST", "chat.postMessage", json={"channel": channel, "text": text})
        return f"Message sent to {channel}"

    @mcp.tool()
    @log_tool_call
    @handle_errors
    async def read_slack_channel(channel: str, count: int = 10) -> str:
        """Read recent messages from a Slack channel.
        channel: channel ID (e.g., 'C0123456789'). Names like '#general' do not work here."""
        data = await call("GET", "conversations.history", params={"channel": channel, "limit": count})
        lines = [f"{m.get('user', 'unknown')}: {m.get('text', '')[:200]}" for m in data.get("messages", [])]
        return "\n".join(lines) or f"No recent messages in {channel}"
