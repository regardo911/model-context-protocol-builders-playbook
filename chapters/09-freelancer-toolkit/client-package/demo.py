# demo.py: shows every step of the pipeline. Needs no database, no Slack and no API key.
import asyncio
import os

import action_server
import analysis_server

from mcp import Client
from mcp.server import MCPServer

demo_data = MCPServer("demo-data")


@demo_data.tool()
def get_recent_customers(hours: int = 24) -> list[dict[str, str]]:
    """Sample customers, so the demo runs anywhere."""
    return [
        {"name": "Ana Ruiz", "email": "ana@northwind.example", "company": "Northwind", "signed_up": "09:12"},
        {"name": "Ben Cole", "email": "ben@gmail.com", "company": "Freelance", "signed_up": "10:40"},
        {"name": "Chi Tran", "email": "chi@contoso.example", "company": "Contoso", "signed_up": "14:05"},
    ]


SAMPLE_REPORT = "(Sample text. Set ANTHROPIC_API_KEY to get a real analysis.)\nTwo of three signups use a company address."


async def main() -> None:
    async with (
        Client(demo_data) as data,
        Client(analysis_server.mcp) as analysis,
        Client(action_server.mcp) as action,
    ):
        customers = (await data.call_tool("get_recent_customers")).structured_content["result"]
        text = "\n".join(" | ".join(c.values()) for c in customers)
        print(f"1. Data server returned {len(customers)} customers\n{text}\n")

        cost = (await analysis.call_tool("estimate_analysis_cost", {"data": text})).structured_content
        print(f"2. Analysis server estimates ${cost['dollars']:.4f}\n")

        report = SAMPLE_REPORT
        if os.environ.get("ANTHROPIC_API_KEY"):
            result = await analysis.call_tool("analyze_signups", {"data": text})
            report = result.content[0].text
        print(f"3. Report\n{report}\n")

        saved = await action.call_tool("save_analysis", {"analysis": report})
        print(f"4. Action server: {saved.content[0].text}")


if __name__ == "__main__":
    asyncio.run(main())
