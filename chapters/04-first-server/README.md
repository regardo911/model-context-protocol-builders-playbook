# Chapter 4: your first server

A weather server with two tools, `get_weather` and `get_forecast`, and a list of cities to try. Chapter 4 asks you to type every line yourself. Do that first. The copy here is for when yours fails and you can't see why:

```bash
diff -w ~/mcp-projects/first-server/server.py chapters/04-first-server/server.py
```

It prints nothing when the two match. Lines with `<` are yours, lines with `>` are from here. `-w` skips over spaces, so for an `IndentationError` run it again without `-w`.

Now ask for the weather, a forecast and the list of cities:

```bash
npx @modelcontextprotocol/inspector --cli python chapters/04-first-server/server.py --method tools/call --tool-name get_weather --tool-arg city="New York"
npx @modelcontextprotocol/inspector --cli python chapters/04-first-server/server.py --method tools/call --tool-name get_forecast --tool-arg city=Lisbon --tool-arg days=2
npx @modelcontextprotocol/inspector --cli python chapters/04-first-server/server.py --method resources/read --uri weather://cities
```

The `"text"` line in each answer has what you asked for: the weather now, two days, eight cities. If it says `Could not get weather for Lisbon (HTTP 503)`, the weather service is busy. Wait a minute.

**Connect it to Claude Desktop.** The config file is `~/Library/Application Support/Claude/claude_desktop_config.json` on a Mac and `%APPDATA%\Claude\claude_desktop_config.json` on Windows. Put this in it, with your own paths:

```json
{
  "mcpServers": {
    "weather": {
      "command": "/full/path/to/model-context-protocol-builders-playbook/.venv/bin/python",
      "args": ["/full/path/to/model-context-protocol-builders-playbook/chapters/04-first-server/server.py"]
    }
  }
}
```

`pwd` in the main folder prints the first part of both paths. On Windows the Python is `.venv\\Scripts\\python.exe`, with every backslash doubled. Quit Claude Desktop, open it again, and ask: "What's the weather in New York?"

Want a server for a service of your own? [`templates/my-connector/`](../../templates/my-connector/README.md) has the same shape, with three empty tools to fill in.
