# file_tools.py: read files, but only inside folders you allow
import os
from pathlib import Path

from tooling import handle_errors, log_tool_call

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

ALLOWED_DIRS = [Path(d).resolve() for d in os.environ.get("ALLOWED_DIRS", "/app/data").split(",") if d]


def validate_path(path: str) -> Path:
    real = Path(path).resolve()  # follows links and removes ".."
    if not any(real.is_relative_to(folder) for folder in ALLOWED_DIRS):
        raise ToolError("Access denied: that path is outside the allowed folders.")
    return real


def register_file_tools(mcp: MCPServer) -> None:
    @mcp.tool()
    @log_tool_call
    @handle_errors
    async def read_text_file(path: str) -> str:
        """Read a text file from the allowed folders."""
        real = validate_path(path)
        if not real.is_file():
            raise ToolError("No such file.")
        return real.read_text(encoding="utf-8")[:20_000]

    @mcp.tool()
    @log_tool_call
    @handle_errors
    async def server_status() -> str:
        """List which settings are present. Never shows a value."""
        names = [n for n in ("DATABASE_URL", "GITHUB_TOKEN", "SLACK_BOT_TOKEN", "VALID_TOKENS") if os.environ.get(n)]
        return f"Status: running\nTools: {len(await mcp.list_tools())}\nSettings present: {', '.join(names) or 'none'}"
