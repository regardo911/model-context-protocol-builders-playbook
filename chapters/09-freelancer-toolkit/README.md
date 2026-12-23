# Chapter 9: the files for a paying client

Take the one you need today. Each block of commands starts and ends in the main folder.

## The demo for the meeting: `client-package/`

```bash
python chapters/09-freelancer-toolkit/client-package/demo.py
```

It prints four numbered steps and saves a report in `client-package/reports/`. The three customers are made up: change them in `demo.py`, so they look like your client's own. Step 3 is sample text until you type `export ANTHROPIC_API_KEY="your-key-here"`. After that it's a real analysis.

You got the job? Copy the folder. It holds the whole Chapter 8 pipeline, and the `README.md` and `SETUP.md` in it are written for the client.

## The agreement: `scope-document.md`

This is Chapter 9's template, filled in for a made-up client, Northwind Marketing. Replace the client, the tools and everything in brackets, and send it before you start work.

## One file for a client with no terminal: `client-database/`

It's the database part of the Chapter 6 server, packed for Claude Desktop. First put your own name in `manifest.json`, where it says `Your Company`. Then:

```bash
cd chapters/09-freelancer-toolkit/client-database
npx @anthropic-ai/mcpb validate manifest.json
npx @anthropic-ai/mcpb pack . client-database.mcpb
cd ../../..
```

You see `Manifest schema validation passes!`, and `client-database.mcpb` is in that folder. Your client opens it with Claude Desktop, clicks Install, and types the database address. Use a database user that can only read: [Chapter 5's page](../05-workspace-server/README.md#postgresql) has the two lines.

## A server as a Python package: `example-weather-mcp/`

This is Chapter 4's server, for clients who have developers. You need `uv`, from Chapter 3.

```bash
cd chapters/09-freelancer-toolkit/example-weather-mcp
uv build
npx @modelcontextprotocol/inspector --cli uvx --from dist/example_weather_mcp-0.1.0-py3-none-any.whl example-weather-mcp --method tools/list
cd ../../..
```

`get_weather` and `get_forecast` are in the list. PyPI is public, so upload general tools only, under a name of your own. `server.json` and the `mcp-name` line in its `README.md` are for the MCP Registry (Chapter 12): put your GitHub username in both.
