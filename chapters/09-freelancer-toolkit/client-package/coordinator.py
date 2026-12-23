# coordinator.py
import asyncio
import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

from mcp import Client, StdioServerParameters

HERE = Path(__file__).resolve().parent
STATE_FILE = HERE / "last_run.json"
MAX_DOLLARS = 0.10

load_dotenv(HERE / ".env", override=True)  # .env wins over an old export in your shell


def server(filename: str, *env_names: str) -> StdioServerParameters:
    """Start one server with this Python, and pass it only the variables it needs."""
    env = {name: os.environ[name] for name in env_names if name in os.environ}
    return StdioServerParameters(command=sys.executable, args=[str(HERE / filename)], env=env)


def root_errors(error: BaseException) -> list[BaseException]:
    """The client wraps errors in groups. Dig out the real ones."""
    if isinstance(error, BaseExceptionGroup):
        return [leaf for inner in error.exceptions for leaf in root_errors(inner)]
    return [error]


async def call(client: Client, tool: str, **arguments):
    """Call a tool. Stop the pipeline if the tool reports an error."""
    result = await client.call_tool(tool, arguments, read_timeout_seconds=120)
    if result.is_error:
        raise RuntimeError(result.content[0].text)
    structured = result.structured_content
    return structured["result"] if structured.keys() == {"result"} else structured


async def run_pipeline() -> None:
    async with (
        Client(server("data_server.py", "DATABASE_URL")) as data,
        Client(server("analysis_server.py", "ANTHROPIC_API_KEY", "ANTHROPIC_BASE_URL", "CLAUDE_MODEL")) as analysis,
        Client(server("action_server.py", "SLACK_BOT_TOKEN", "SLACK_API_URL")) as action,
    ):
        print("Connected to 3 servers")

        print("\n--- Step 1: Fetching customer data ---")
        last_seen = json.loads(STATE_FILE.read_text())["last_seen"] if STATE_FILE.exists() else None
        customers = await call(data, "get_recent_customers", hours=24, after=last_seen)
        if not customers:
            print("No new signups. Pipeline complete.")
            return
        if len(customers) > 500:
            print(f"WARNING: {len(customers)} records. Truncating to 500.")
            customers = customers[-500:]  # the oldest 500. The next run picks up the rest
        print(f"Got {len(customers)} records")
        text = "\n".join(f"{c['name']} ({c['email']}) - {c['company']} - {c['signed_up']}" for c in customers)

        print("\n--- Step 2: Cost estimate ---")
        cost = await call(analysis, "estimate_analysis_cost", data=text)
        print(f"About ${cost['dollars']:.4f}")
        if cost["dollars"] > MAX_DOLLARS:
            raise RuntimeError(f"Estimated cost ${cost['dollars']:.4f} is over the ${MAX_DOLLARS:.2f} limit")

        print("\n--- Step 3: Running analysis ---")
        report = await call(analysis, "analyze_signups", data=text, context="B2B SaaS product, $99/mo per seat")
        print(f"Analysis complete ({len(report)} characters)")

        print("\n--- Step 4: Delivering the report ---")
        channel = os.environ.get("SLACK_CHANNEL_ID")
        if channel and os.environ.get("SLACK_BOT_TOKEN"):
            print(await call(action, "post_analysis_to_slack", channel=channel, analysis=report))
        else:
            print(await call(action, "save_analysis", analysis=report))

        # Remember the newest signup, but only after delivery worked.
        STATE_FILE.write_text(json.dumps({"last_seen": customers[0]["signed_up"]}))
        print("\nPipeline complete.")


if __name__ == "__main__":
    try:
        asyncio.run(run_pipeline())
    except Exception as error:
        for cause in root_errors(error):
            print(f"Pipeline failed: {cause}", file=sys.stderr)
        sys.exit(1)
