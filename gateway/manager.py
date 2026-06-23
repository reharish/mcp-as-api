import logging
import os
from contextlib import AsyncExitStack
from typing import Dict, List, Optional
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.client.sse import sse_client
from gateway.config import ServerConfig, load_mcp_config

logger = logging.getLogger("mcp_gateway")

class McpSessionManager:
    def __init__(self):
        self.sessions: Dict[str, ClientSession] = {}
        self.exit_stack = AsyncExitStack()
        self.statuses: Dict[str, str] = {}
        self.errors: Dict[str, str] = {}

    async def start(self):
        config = load_mcp_config()
        # Initialize statuses for all configured servers
        for server_id in config.mcpServers.keys():
            self.statuses[server_id] = "Disconnected"
            self.errors[server_id] = None

        for server_id, server_config in config.mcpServers.items():
            try:
                await self.connect_server(server_id, server_config)
            except Exception as e:
                logger.exception(f"Failed to connect to server '{server_id}'")
                self.statuses[server_id] = "Error"
                self.errors[server_id] = str(e)

    async def connect_server(self, server_id: str, config: ServerConfig):
        logger.info(f"Connecting to MCP server '{server_id}'...")
        if config.is_stdio:
            env = os.environ.copy()
            if config.env:
                env.update(config.env)
                
            server_params = StdioServerParameters(
                command=config.command,
                args=config.args or [],
                env=env
            )
            
            read_stream, write_stream = await self.exit_stack.enter_async_context(
                stdio_client(server_params)
            )
            session = await self.exit_stack.enter_async_context(
                ClientSession(read_stream, write_stream)
            )
            await session.initialize()
            self.sessions[server_id] = session
            self.statuses[server_id] = "Connected"
            self.errors[server_id] = None
            logger.info(f"Successfully connected to '{server_id}' via Stdio.")
            
        elif config.is_sse:
            read_stream, write_stream = await self.exit_stack.enter_async_context(
                sse_client(url=config.url)
            )
            session = await self.exit_stack.enter_async_context(
                ClientSession(read_stream, write_stream)
            )
            await session.initialize()
            self.sessions[server_id] = session
            self.statuses[server_id] = "Connected"
            self.errors[server_id] = None
            logger.info(f"Successfully connected to '{server_id}' via SSE.")
        else:
            raise ValueError(f"Invalid server configuration for '{server_id}': must specify either command (stdio) or url (sse)")

    async def stop(self):
        logger.info("Closing all MCP sessions...")
        await self.exit_stack.aclose()
        self.sessions.clear()
        self.statuses.clear()
        self.errors.clear()
        logger.info("All MCP sessions closed.")

    def get_session(self, server_id: str) -> Optional[ClientSession]:
        return self.sessions.get(server_id)

    def list_servers(self) -> List[Dict]:
        return [
            {
                "id": server_id,
                "status": self.statuses.get(server_id, "Disconnected"),
                "error": self.errors.get(server_id),
            }
            for server_id in self.statuses.keys()
        ]
