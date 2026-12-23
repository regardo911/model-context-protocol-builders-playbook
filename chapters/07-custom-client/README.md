# Chapter 7: your own client program

A program of yours in place of Claude Desktop. It starts a server, asks which tools it has, and calls them. Claude, an OpenAI model or a model on your own computer picks the tool.

## First, without a key

Start PostgreSQL first, from [Chapter 5's page](../05-workspace-server/README.md#postgresql). `client.py` starts the Chapter 6 server by itself.

```bash
cd chapters/07-custom-client
export MCP_SERVER=../06-production-server/server.py
export DATABASE_URL="postgresql://postgres:devpass@localhost/mydb"
python client.py
python multi_server.py ../04-first-server/server.py
```

The first program prints `Connected with MCP version …`, the five tools, and `customers: 2 rows`. The second runs two servers at once. It prints which one owns each tool, the weather in Oslo, and your tables.

For a server of your own, put its path in `MCP_SERVER`. `client.py` calls `list_tables` at the end, so change that name to one of your tools.

## Then let Claude pick the tool

This needs an Anthropic key with credit. A Claude subscription doesn't include one.

```bash
export ANTHROPIC_API_KEY="your-key-here"
python ask.py "How many customers do we have?"
python cli_client.py
```

`ask.py` prints a `[calling …]` line for each tool, then the answer. `cli_client.py` is a chat, and `quit` ends it. `Could not resolve authentication method` at the end of a long error means the key isn't set in this terminal.

To chat with the Chapter 6 server while it's running on its own:

```bash
MCP_URL=http://127.0.0.1:8080/mcp python cli_client.py
```

## Another model

In `ask.py`, change `ask_with_claude` to one of these:

| Name | What it needs |
|---|---|
| `ask_with_openai` | `export OPENAI_API_KEY="your-key-here"` |
| `ask_with_local_llm` | Ollama, and `ollama pull qwen3.5:9b`. For a model you already have, `export LOCAL_MODEL="…"` with the full name from `ollama list`, tag included |

## In your own project

- `.mcp.json.example` goes into your project folder as `.mcp.json`, with your own paths and database address in it. VS Code and Claude Code then find your server.
- `error_handling.py` has two functions to import. `safe_tool_call` turns a slow tool or a lost server into a sentence, so your program keeps running. `call_llm_with_retry` asks Claude up to three times, with a wait after a rate limit.
- Your client program passes only `DATABASE_URL` to the server. If the server needs more, such as `GITHUB_TOKEN`, add it to `env` in `client.py`.
