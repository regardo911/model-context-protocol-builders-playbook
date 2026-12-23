# analysis_server.py
import os

import anthropic
from pydantic import BaseModel

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

mcp = MCPServer("analysis-server")

MODEL = os.environ.get("CLAUDE_MODEL", "claude-sonnet-5-6")
# US dollars per million tokens for the model above. Check the vendor's price page before you quote a client.
INPUT_PRICE = 2.00
OUTPUT_PRICE = 10.00


class CostEstimate(BaseModel):
    input_tokens: int
    output_tokens: int
    dollars: float


@mcp.tool()
async def analyze_signups(data: str, context: str = "") -> str:
    """Analyze customer signup data and generate insights.
    data: raw signup data to analyze
    context: optional business context to inform the analysis"""
    prompt = f"""Analyze these customer signups and provide:
1. A one-paragraph summary
2. Notable patterns (business vs consumer email, timing)
3. Three specific follow-up actions for the sales team

Keep it under 200 words. Be specific, not generic.
{f'Business context: {context}' if context else ''}

Signup data:
{data}"""
    try:
        response = await anthropic.AsyncAnthropic().messages.create(
            model=MODEL, max_tokens=4096, messages=[{"role": "user", "content": prompt}]
        )
    except anthropic.APIError as e:
        raise ToolError(f"Claude API call failed: {e}") from e
    text = "".join(block.text for block in response.content if block.type == "text")
    if not text:
        raise ToolError(f"Claude returned no text (stop reason: {response.stop_reason}).")
    return text


@mcp.tool()
async def estimate_analysis_cost(data: str) -> CostEstimate:
    """Estimate the API cost of analyzing this data before running it."""
    input_tokens = len(data) // 3 + 200  # rough: 3 characters per token, plus the prompt
    output_tokens = 1500  # the answer, plus the model's thinking
    dollars = (input_tokens * INPUT_PRICE + output_tokens * OUTPUT_PRICE) / 1_000_000
    return CostEstimate(input_tokens=input_tokens, output_tokens=output_tokens, dollars=round(dollars, 4))


if __name__ == "__main__":
    mcp.run()
