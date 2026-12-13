"""Run the Google Ads MCP server over stdio.

For MCP clients that start a local process (Claude Desktop, Cursor, VS Code, ...)
and for directories that list the tools by starting the server (Glama).
The tools are listed without any Google settings. To call them, set
GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET (an OAuth client of your own) and
GOOGLE_REFRESH_TOKEN (a refresh token of that client with the Google Ads scope (adwords)).
Google Ads also needs GADS_DEVELOPER_TOKEN.

    python google_ads/stdio.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ["MCP_TRANSPORT"] = "stdio"

from shared import annotations, tool_design  # noqa: E402

import google_ads.server as server  # noqa: E402

tool_design.apply(server.mcp, "gads")   # consolidated tools, parameter docs, descriptions
annotations.apply(server.mcp, "gads")   # title + read/write hints on every tool


def main():
    server.mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
