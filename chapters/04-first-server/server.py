import httpx2

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

mcp = MCPServer("weather")

WEATHER_API = "https://wttr.in"


async def fetch(city: str, params: dict[str, str]) -> httpx2.Response:
    async with httpx2.AsyncClient(timeout=20) as client:
        response = await client.get(f"{WEATHER_API}/{city}", params=params)
    if response.status_code != 200:
        raise ToolError(f"Could not get weather for {city} (HTTP {response.status_code}).")
    return response


@mcp.tool()
async def get_weather(city: str) -> str:
    """Get current weather for a city."""
    return (await fetch(city, {"format": "3"})).text


@mcp.tool()
async def get_forecast(city: str, days: int = 3) -> str:
    """Get a daily forecast for a city. The service covers today plus two days."""
    data = (await fetch(city, {"format": "j1"})).json()
    lines = [
        f"{day['date']}: {day['mintempC']} to {day['maxtempC']} C"
        for day in data["weather"][:days]
    ]
    return "\n".join(lines)


@mcp.resource("weather://cities")
async def list_cities() -> str:
    """List of example cities to try."""
    return "\n".join(["New York", "London", "Tokyo", "Paris", "Sydney", "Berlin", "Toronto", "Mumbai"])


if __name__ == "__main__":
    mcp.run()
