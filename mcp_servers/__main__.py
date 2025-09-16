from threading import Thread
from mcp.server.fastmcp import FastMCP

from mcp_servers.search_engine import search_web
from mcp_servers.exchange_rates import get_exchange_rate


def setup_search_tools(host: str = "127.0.0.1", port: int = 10090):
    mcp = FastMCP(name="Search tools", host=host, port=port)
    for tool in [search_web]:
        mcp.add_tool(tool, description=tool.__doc__)
    mcp.run(transport="streamable-http")


def setup_exchange_tools(host: str = "127.0.0.1", port: int = 10091):
    mcp = FastMCP(name="Currency exchange tools", host=host, port=port)
    for tool in [get_exchange_rate]:
        mcp.add_tool(tool, description=tool.__doc__)
    mcp.run(transport="streamable-http")


def main():
    threads = [
        Thread(target=setup_search_tools, daemon=True),
        Thread(target=setup_exchange_tools, daemon=True),
    ]

    for t in threads:
        t.start()

    for t in threads:
        t.join()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        exit(0)
