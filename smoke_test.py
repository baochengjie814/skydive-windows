"""Check MCP discovery without sending a desktop task."""
import asyncio
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def check():
    params = StdioServerParameters(
        command=sys.executable, args=["-I", "-X", "utf8", sys.argv[1]]
    )
    async with asyncio.timeout(30), stdio_client(params) as streams:
        async with ClientSession(*streams) as session:
            await session.initialize()
            tools = await session.list_tools()
            if not any(tool.name == "computer_delegate" for tool in tools.tools):
                raise RuntimeError("MCP server did not advertise computer_delegate")
    print("MCP OK: computer_delegate")


if __name__ == "__main__":
    asyncio.run(check())
