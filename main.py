import logging
from contextlib import asynccontextmanager
from typing import Dict, Any, Optional

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from gateway.config import settings
from gateway.manager import McpSessionManager
from gateway.auth import verify_api_key

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("mcp_gateway")

# Initialize MCP manager
manager = McpSessionManager()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Connect to MCP servers configured in config file
    logger.info("Starting up MCP Gateway...")
    await manager.start()
    yield
    # Shutdown: Terminate connections and cleanup
    logger.info("Shutting down MCP Gateway...")
    await manager.stop()

# Initialize FastAPI application
app = FastAPI(
    title="MCP-as-API Gateway",
    description="HTTP REST Gateway for Model Context Protocol servers",
    version="1.0.0",
    lifespan=lifespan
)

# Enable CORS for frontend compatibility
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Helper function to get an active session or raise 404/503
def get_active_session(server_id: str):
    session = manager.get_session(server_id)
    if not session:
        # Check if the server is in the config but failed to connect
        server_statuses = {s["id"]: s for s in manager.list_servers()}
        if server_id in server_statuses:
            status_info = server_statuses[server_id]
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=f"Server '{server_id}' is configured but not connected. Status: {status_info['status']}. Error: {status_info['error']}"
            )
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"MCP server '{server_id}' not found or not configured."
        )
    return session

class CallToolRequest(BaseModel):
    arguments: Optional[Dict[str, Any]] = Field(default_factory=dict)

# Endpoints

@app.get(
    "/servers",
    summary="List configured MCP servers",
    dependencies=[Depends(verify_api_key)]
)
async def list_servers():
    """
    Returns a list of all configured MCP servers and their connection statuses.
    """
    return manager.list_servers()

@app.get(
    "/servers/{server_id}/tools",
    summary="List tools of an MCP server",
    dependencies=[Depends(verify_api_key)]
)
async def list_tools(server_id: str):
    """
    Returns a list of all tools exposed by the specified MCP server.
    """
    session = get_active_session(server_id)
    try:
        result = await session.list_tools()
        return result.model_dump()
    except Exception as e:
        logger.exception(f"Error listing tools for server '{server_id}'")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list tools from server: {str(e)}"
        )

@app.post(
    "/servers/{server_id}/tools/{tool_name}",
    summary="Execute a tool on an MCP server",
    dependencies=[Depends(verify_api_key)]
)
async def call_tool(server_id: str, tool_name: str, request: CallToolRequest):
    """
    Executes a specific tool on the specified MCP server with arguments.
    """
    session = get_active_session(server_id)
    try:
        logger.info(f"Calling tool '{tool_name}' on server '{server_id}' with args: {request.arguments}")
        result = await session.call_tool(tool_name, arguments=request.arguments or {})
        return result.model_dump()
    except Exception as e:
        logger.exception(f"Error calling tool '{tool_name}' on server '{server_id}'")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to execute tool: {str(e)}"
        )

@app.get(
    "/servers/{server_id}/resources",
    summary="List resources of an MCP server",
    dependencies=[Depends(verify_api_key)]
)
async def list_resources(server_id: str):
    """
    Returns a list of all resources exposed by the specified MCP server.
    """
    session = get_active_session(server_id)
    try:
        result = await session.list_resources()
        return result.model_dump()
    except Exception as e:
        logger.exception(f"Error listing resources for server '{server_id}'")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list resources from server: {str(e)}"
        )

@app.get(
    "/servers/{server_id}/prompts",
    summary="List prompts of an MCP server",
    dependencies=[Depends(verify_api_key)]
)
async def list_prompts(server_id: str):
    """
    Returns a list of all prompts exposed by the specified MCP server.
    """
    session = get_active_session(server_id)
    try:
        result = await session.list_prompts()
        return result.model_dump()
    except Exception as e:
        logger.exception(f"Error listing prompts for server '{server_id}'")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list prompts from server: {str(e)}"
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=True
    )
