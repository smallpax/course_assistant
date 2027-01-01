import asyncio
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client


def print_available_tools(tools):
    print(tools)
    for tool in tools:
        print("----------")
        print(f'name: {tool.name}')
        print(f'description: {tool.description}')
        print(f'schema: {tool.input_schema}')

async def discover():
    async with streamable_http_client("http://localhost:8001/mcp") as (r, w):
        async with ClientSession(r, w) as session:
            await session.initialize()
            tools = (await session.list_tools()).tools
            print_available_tools(tools)
            
if __name__ == "__main__":
    asyncio.run(discover())
