# action_server.py
import os
from datetime import datetime
from pathlib import Path

import httpx2

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

mcp = MCPServer("action-server")

SLACK_API = os.environ.get("SLACK_API_URL", "https://slack.com/api")
REPORT_DIR = Path(__file__).parent / "reports"


@mcp.tool()
async def post_analysis_to_slack(channel: str, analysis: str, mention_users: str = "") -> str:
    """Post an analysis report to a Slack channel.
    channel: Slack channel ID
    analysis: the analysis text to post
    mention_users: comma-separated Slack user IDs to @mention"""
    mentions = " ".join(f"<@{u.strip()}>" for u in mention_users.split(",") if u.strip())
    text = f"{mentions}\n*Daily Signup Analysis*\n\n{analysis}".strip()
    async with httpx2.AsyncClient(timeout=20) as client:
        resp = await client.post(
            f"{SLACK_API}/chat.postMessage",
            headers={"Authorization": f"Bearer {os.environ.get('SLACK_BOT_TOKEN', '')}"},
            json={"channel": channel, "text": text},
        )
    data = resp.json()
    if not data.get("ok"):
        raise ToolError(f"Slack refused the message: {data.get('error', 'unknown error')}")
    return f"Analysis posted to {channel}"


@mcp.tool()
async def save_analysis(analysis: str) -> str:
    """Save an analysis report to a file. Use this when there is no Slack workspace."""
    REPORT_DIR.mkdir(exist_ok=True)
    path = REPORT_DIR / f"signups-{datetime.now():%Y%m%d-%H%M%S}.md"
    path.write_text(f"# Daily Signup Analysis\n\n{analysis}\n", encoding="utf-8")
    return f"Analysis saved to {path}"


if __name__ == "__main__":
    mcp.run()
