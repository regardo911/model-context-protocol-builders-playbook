# example-weather-mcp

<!-- mcp-name: io.github.your-username/example-weather-mcp -->

Weather tools for Claude and other MCP clients. `get_weather` gives the weather now, `get_forecast` gives today and the next two days. The data comes from wttr.in, so you need no key, only [uv](https://docs.astral.sh/uv/).

Put this in your client's config file, with the name this package has on PyPI:

```json
{
  "mcpServers": {
    "weather": { "command": "uvx", "args": ["your-package-name"] }
  }
}
```
