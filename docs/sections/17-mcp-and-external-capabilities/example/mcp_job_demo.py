# --8<-- [start:complete]
"""Local MCP client/server demo using fictional Northstar job listings."""

import anyio
import json
from pathlib import Path
import sys

from mcp import Client, StdioServerParameters
from mcp.server import MCPServer

# --8<-- [start:server-setup]
mcp = MCPServer("Northstar Jobs")

JOBS = [
    {"title": "Bookshop Operations Assistant", "city": "Taipei", "schedule": "day shift"},
    {"title": "Editorial Assistant", "city": "Taipei", "schedule": "hybrid"},
    {"title": "Store Coordinator", "city": "Taichung", "schedule": "day shift"},
]
# --8<-- [end:server-setup]

# --8<-- [start:search-jobs]
@mcp.tool()
def search_jobs(city: str) -> str:
    """Find sample Northstar Books roles in a city."""
    matches = [job for job in JOBS if job["city"].casefold() == city.casefold()]
    return json.dumps(matches, ensure_ascii=False, indent=2)
# --8<-- [end:search-jobs]

# --8<-- [start:client-call]
async def main() -> None:
    server = StdioServerParameters(
        command=sys.executable,
        args=[str(Path(__file__).resolve()), "--server"],
    )

    async with Client(server) as client:
        available = await client.list_tools()
        if not any(tool.name == "search_jobs" for tool in available.tools):
            raise RuntimeError("The MCP server did not list search_jobs")

        result = await client.call_tool("search_jobs", {"city": "Taipei"})
        if result.is_error:
            raise RuntimeError("The MCP tool returned an error")
        print(result.content[0].text)
# --8<-- [end:client-call]


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--server":
        mcp.run()
    else:
        anyio.run(main)
# --8<-- [end:complete]
