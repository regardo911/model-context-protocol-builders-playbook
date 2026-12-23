# github_tools.py
import os

import httpx2

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

GITHUB_API = os.environ.get("GITHUB_API_URL", "https://api.github.com")


def register_github_tools(mcp: MCPServer, token: str) -> None:
    """Register GitHub tools with the MCP server."""

    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2026-03-10",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"

    async def call(method: str, path: str, **kwargs) -> httpx2.Response:
        async with httpx2.AsyncClient(headers=headers, timeout=20) as client:
            resp = await client.request(method, f"{GITHUB_API}{path}", **kwargs)
        if resp.status_code >= 400:
            raise ToolError(f"GitHub answered {resp.status_code}: {resp.text[:200]}")
        return resp

    @mcp.tool()
    async def create_github_issue(repo: str, title: str, body: str, labels: str = "") -> str:
        """Create a GitHub issue in a repository.
        repo format: owner/repo (e.g., 'acme/backend')
        labels: comma-separated label names"""
        label_list = [l.strip() for l in labels.split(",") if l.strip()]
        resp = await call(
            "POST", f"/repos/{repo}/issues", json={"title": title, "body": body, "labels": label_list}
        )
        data = resp.json()
        return f"Created issue #{data['number']}: {data['html_url']}"

    @mcp.tool()
    async def search_github_code(repo: str, query: str) -> str:
        """Search for code in a GitHub repository. Returns matching file paths.
        Needs a GitHub token."""
        resp = await call("GET", "/search/code", params={"q": f"{query} repo:{repo}"})
        items = resp.json().get("items", [])
        return "\n".join(item["path"] for item in items[:10]) or f"No results for '{query}' in {repo}"

    @mcp.tool()
    async def list_recent_prs(repo: str, state: str = "open") -> str:
        """List recent pull requests for a repository."""
        resp = await call("GET", f"/repos/{repo}/pulls", params={"state": state, "per_page": 10})
        lines = [f"#{pr['number']} {pr['title']} by {pr['user']['login']} ({pr['state']})" for pr in resp.json()]
        return "\n".join(lines) or f"No {state} PRs in {repo}"
