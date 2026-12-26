"""Client MCP pour consommer les tools du serveur mcp_server/.

Utilise langchain-mcp-adapters pour convertir les tools MCP en LangChain BaseTool.
Le serveur MCP est lancé en sous-processus stdio.
"""
import sys
import logging
from pathlib import Path
from langchain_mcp_adapters.client import MultiServerMCPClient

logger = logging.getLogger(__name__)

MCP_SERVER_PATH = str(Path(__file__).parents[3] / "mcp_server" / "server.py")


async def get_mcp_tools() -> list:
    """Charge les tools exposés par le serveur MCP en stdio."""
    client = MultiServerMCPClient(
        {
            "medical-red-flags": {
                "command": sys.executable,
                "args": [MCP_SERVER_PATH],
                "transport": "stdio",
            }
        }
    )
    tools = await client.get_tools()
    logger.info("MCP: %d tool(s) chargé(s)", len(tools))
    return tools
