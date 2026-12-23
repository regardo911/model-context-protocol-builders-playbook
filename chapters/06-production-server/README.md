# Chapter 6: the production server

The Chapter 5 server, made ready for other people's data: a check on every query, limits on GitHub calls, retries for code search, a log file and a health page.

Start PostgreSQL first, from [Chapter 5's page](../05-workspace-server/README.md#postgresql).

## Start it, then try to break it

```bash
cd chapters/06-production-server
export DATABASE_URL="postgresql://postgres:devpass@localhost/mydb"
MCP_TRANSPORT=http python server.py
```

Leave it running and open a second terminal. These three work from any folder:

```bash
curl http://127.0.0.1:8080/health
npx @modelcontextprotocol/inspector --cli http://127.0.0.1:8080/mcp --method tools/call --tool-name list_tables
npx @modelcontextprotocol/inspector --cli http://127.0.0.1:8080/mcp --method tools/call --tool-name query_database --tool-arg 'query={"sql": "DROP TABLE customers"}'
```

1. `{"status":"healthy","database":"up","uptime_seconds":7,"tools_registered":5}`, with your own seconds. `up` means the database answered at startup. The page doesn't look again.
2. `customers: 2 rows`
3. `Only SELECT queries are allowed`, with `"isError": true`. The table is still there, and the last line of `mcp_server.log` in this folder ends in `rejected arguments: ['query.sql']`.

## Connect it

Claude Code, while the server is running (any name works, except `workspace`):

```bash
claude mcp add --transport http workspace-server http://127.0.0.1:8080/mcp
```

Claude Desktop starts the server by itself. Take the JSON from [Chapter 5's page](../05-workspace-server/README.md#in-claude-desktop), put in this folder's `server.py`, and use this `env`, plus your token lines:

```json
"env": {
  "DATABASE_URL": "postgresql://postgres:devpass@localhost/mydb",
  "LOG_FILE": "/full/path/to/mcp_server.log"
}
```

Without the `LOG_FILE` line the server crashes there: Claude Desktop starts it from a folder where it can't write a file.

## Ask before you delete

`ask_first.py` is a small server of its own, with two made-up customers. Show it to a paying client who asks "What if the AI deletes something?"

```bash
mcp dev ask_first.py
```

The Inspector opens in your browser (this needs `uv`, from Chapter 3). Flip the server's switch and run `delete_customer` with `1`. A window asks "Delete Ada? This cannot be undone." Press **Decline**, and Ada stays.

## Your own tools

Import these two, and put them under `@mcp.tool()` in this order:

```python
from tooling import handle_errors, log_tool_call

@mcp.tool()
@log_tool_call
@handle_errors
async def your_tool(name: str) -> str:
    """Say what the tool does. Claude reads this line."""
```

When a tool answers `The tool failed. The details are in the server log.`, read `mcp_server.log`. An overloaded GitHub looks like that too.
